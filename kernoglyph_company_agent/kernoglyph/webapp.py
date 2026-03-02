from __future__ import annotations

import json
import threading
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

from .graph import build_graph
from .routers import infer_deploy_target, infer_mode, infer_stack, slugify_project_name
from .state import KernoglyphState

BUILD_DB: dict[str, dict] = {}
DB_LOCK = threading.Lock()
TERMINAL = {"SUCCESS", "FAILED", "CANCELED"}


def _artifact_root(build_id: str) -> Path:
    return Path(__file__).resolve().parents[1] / "artifacts" / build_id


def _read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _run_build(state: KernoglyphState) -> None:
    out = build_graph().invoke(state)
    out = KernoglyphState.model_validate(out)
    with DB_LOCK:
        BUILD_DB[out.build_id].update(
            {
                "status": out.build_status,
                "summary": out.handoff_summary,
                "project": str(out.output_path),
                "mode": out.mode,
                "stack": out.stack,
                "deploy": out.deploy_target,
                "deploy_notes": out.deploy_notes,
                "parent_build_id": out.parent_build_id,
            }
        )


def _ceo_reply(text: str) -> dict:
    lower = text.lower()
    if "proceed" in lower or "change" in lower:
        return {
            "role": "ceo",
            "content": "CHANGE_ORDER: {title:'Requested update',requested_changes:['Apply user-requested changes'],impacted_teams:['pm','fe','be'],mode_recommendation:'enterprise',risks:['scope drift'],estimated_scope:'medium'}",
        }
    return {"role": "ceo", "content": "CEO: Review testing evidence and pick an action button or submit specific changes."}


class KernoglyphHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, html: str, status: int = 200):
        raw = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length) if length > 0 else b"{}"
        try:
            return json.loads(data.decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if path == "/":
            self._send_html(
                """
                <html><body><h1>Kernoglyph</h1>
                <p>Create Build</p>
                <form action='/create' method='get'>
                  <input name='request' size='80' value='Build a FastAPI tasks API. Deploy to Render.' />
                  <button>Create</button>
                </form>
                </body></html>
                """
            )
            return
        if path == "/create":
            qs = parse_qs(urlparse(self.path).query)
            req = qs.get("request", ["Build a FastAPI tasks API. Deploy to Render."])[0]
            build_id = self._create_build(req)
            self.send_response(302)
            self.send_header("Location", f"/builds/{build_id}/chat")
            self.end_headers()
            return

        if path.startswith("/api/builds/") and path.endswith("/testing"):
            build_id = path.split("/")[3]
            root = _artifact_root(build_id)
            self._send_json(
                200,
                {
                    "timeline": _read_jsonl(root / "event_log.jsonl"),
                    "commands": _read_json(root / "command_log.json", []),
                    "tests": _read_json(root / "test_report.json", []),
                    "fixes": _read_json(root / "fix_log.json", []),
                    "meetings": _read_json(root / "meeting_log.json", []),
                    "artifacts": [p.name for p in root.glob("*")],
                },
            )
            return

        if path.startswith("/api/builds/") and path.endswith("/chat"):
            build_id = path.split("/")[3]
            with DB_LOCK:
                row = BUILD_DB.get(build_id)
            if not row:
                self._send_json(404, {"error": "Build not found"})
                return
            self._send_json(200, {"messages": row.get("messages", [])})
            return

        if path.startswith("/api/builds/") and path.endswith("/ceo-summary"):
            build_id = path.split("/")[3]
            with DB_LOCK:
                row = BUILD_DB.get(build_id)
            if not row:
                self._send_json(404, {"error": "Build not found"})
                return
            if row.get("status") not in TERMINAL:
                self._send_json(409, {"error": "Summary will appear after build completes."})
                return
            self._send_json(200, _read_json(_artifact_root(build_id) / "ceo_summary.json", {}))
            return

        if path.startswith("/api/builds/"):
            build_id = path.split("/")[3]
            with DB_LOCK:
                row = BUILD_DB.get(build_id)
            if not row:
                self._send_json(404, {"error": "Build not found"})
                return
            self._send_json(200, row)
            return

        if path.startswith("/builds/") and path.endswith("/testing"):
            build_id = path.split("/")[2]
            root = _artifact_root(build_id)
            timeline = _read_jsonl(root / "event_log.jsonl")
            commands = _read_json(root / "command_log.json", [])
            rows = "".join(f"<li>{e.get('stage','?')}: {e.get('detail','')}</li>" for e in timeline)
            cmds = "".join(f"<li><code>{c.get('cmd','')}</code> rc={c.get('returncode','')}</li>" for c in commands)
            self._send_html(f"<html><body><h1>Build Testing Evidence</h1><ul>{rows}</ul><h2>Commands</h2><ul>{cmds}</ul></body></html>")
            return

        if path.startswith("/builds/") and path.endswith("/chat"):
            build_id = path.split("/")[2]
            with DB_LOCK:
                row = BUILD_DB.get(build_id)
            if not row:
                self._send_html("<html><body>Build not found</body></html>", 404)
                return
            disabled = row["status"] not in TERMINAL
            summary = "<p>Summary will appear after build completes.</p>"
            if not disabled:
                summary = f"<pre>{json.dumps(_read_json(_artifact_root(build_id)/'ceo_summary.json',{}), indent=2)}</pre>"
            da = "disabled" if disabled else ""
            banner = "Chat unlocks when build is complete." if disabled else "Chat enabled."
            self._send_html(f"""
            <html><body><h1>Build Chat</h1><p>{banner}</p>
            <h2>CEO Summary Card</h2>{summary}
            <button onclick=\"sendTemplate('CEO: Please rebuild this project in enterprise mode and prioritize security/testing.')\" {da}>Rebuild in Enterprise Mode</button>
            <button onclick=\"sendTemplate('CEO: Apply fixes only and keep scope unchanged.')\" {da}>Apply Fixes Only</button>
            <button onclick=\"sendTemplate('CEO: Add Authentication')\" {da}>Add Authentication</button>
            <pre id='thread'></pre>
            <input id='msg' {da}/><button onclick='sendMsg()' {da}>Send</button>
            <script>
              async function refresh(){{
                const r=await fetch('/api/builds/{build_id}/chat');
                const d=await r.json();
                document.getElementById('thread').innerText=JSON.stringify(d.messages,null,2);
              }}
              async function sendMsg(){{
                const m=document.getElementById('msg').value;
                await fetch('/api/builds/{build_id}/chat',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify({{message:m}})}});
                refresh();
              }}
              async function sendTemplate(m){{
                await fetch('/api/builds/{build_id}/chat',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify({{message:m}})}});
                refresh();
              }}
              refresh();
            </script>
            </body></html>""")
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self):  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/builds":
            body = self._read_json_body()
            req = body.get("request", "Build a FastAPI tasks API. Deploy to Render.")
            build_id = self._create_build(
                req,
                mode=body.get("mode", "auto"),
                deploy=body.get("deploy", "auto"),
                dry_run=bool(body.get("dry_run", False)),
                user_api_key=body.get("user_api_key"),
                llm_model=body.get("llm_model", "llama3.2:3b"),
            )
            self._send_json(200, {"build_id": build_id, "status": "RUNNING"})
            return

        if path.startswith("/api/builds/") and path.endswith("/chat"):
            build_id = path.split("/")[3]
            body = self._read_json_body()
            message = body.get("message", "")
            with DB_LOCK:
                row = BUILD_DB.get(build_id)
            if not row:
                self._send_json(404, {"error": "Build not found"})
                return
            if row["status"] not in TERMINAL:
                self._send_json(409, {"error": "Chat unlocks when build is complete."})
                return

            msg = {"role": "user", "content": message}
            reply = _ceo_reply(message)
            with DB_LOCK:
                row["messages"].append(msg)
                row["messages"].append(reply)
            root = _artifact_root(build_id)
            root.mkdir(parents=True, exist_ok=True)
            (root / "chat.json").write_text(json.dumps(row["messages"], indent=2), encoding="utf-8")

            if "proceed" in message.lower():
                child = self._create_build(message, dry_run=True)
                with DB_LOCK:
                    row["children"].append(child)
                (root / "change_orders.json").write_text(json.dumps(row["children"], indent=2), encoding="utf-8")

            self._send_json(200, {"messages": row["messages"]})
            return

        self._send_json(404, {"error": "Not found"})

    def _create_build(
        self,
        req: str,
        mode: str = "auto",
        deploy: str = "auto",
        dry_run: bool = True,
        user_api_key: str | None = None,
        llm_model: str = "llama3.2:3b",
    ) -> str:
        build_id = str(uuid4())
        resolved_mode = infer_mode(req, mode)
        stack = infer_stack(req)
        resolved_deploy = infer_deploy_target(req, deploy)
        project_name = slugify_project_name(req)
        output_path = Path(__file__).resolve().parents[1] / "workspace" / project_name
        state = KernoglyphState(
            request=req,
            mode=resolved_mode,
            stack=stack,
            deploy_target=resolved_deploy,
            dry_run=dry_run,
            project_name=project_name,
            output_path=output_path,
            build_id=build_id,
            user_api_key=user_api_key,
            llm_model=llm_model,
        )
        with DB_LOCK:
            BUILD_DB[build_id] = {"build_id": build_id, "status": "RUNNING", "request": req, "messages": [], "children": []}
        threading.Thread(target=_run_build, args=(state,), daemon=True).start()
        return build_id


def run_server(host: str = "0.0.0.0", port: int = 8000):
    server = ThreadingHTTPServer((host, port), KernoglyphHandler)
    print(f"Kernoglyph web running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
