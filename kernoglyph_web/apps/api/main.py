from __future__ import annotations

import json
import queue
import threading
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from apps.worker.runner import run_job
from kernoglyph_core import BuildState

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
WORKSPACE = ROOT / "workspace"

app = FastAPI(title="Kernoglyph API")
EVENT_QUEUES: dict[str, queue.Queue] = {}
BUILD_STATE: dict[str, dict] = {}
LOCK = threading.Lock()


class BuildIn(BaseModel):
    user_request: str
    mode: str = "auto"
    deploy: str = "none"


def _resolve_mode(req: str, mode: str) -> str:
    if mode in {"fast", "enterprise"}:
        return mode
    return "enterprise" if any(k in req.lower() for k in ["enterprise", "security", "compliance", "soc2", "hipaa", "thorough"]) else "fast"


def _resolve_stack(req: str) -> str:
    return "nextjs" if any(k in req.lower() for k in ["next.js", "nextjs", "dashboard", "frontend"]) else "fastapi"


def _slug(req: str) -> str:
    return "-".join(req.lower().split())[:40] or "kernoglyph-project"


@app.post("/api/builds")
def create_build(payload: BuildIn):
    build_id = str(uuid4())
    mode = _resolve_mode(payload.user_request, payload.mode)
    stack = _resolve_stack(payload.user_request)
    state = BuildState(
        build_id=build_id,
        user_request=payload.user_request,
        mode=mode,
        deploy=payload.deploy,
        stack=stack,
        project_name=_slug(payload.user_request),
    )

    q: queue.Queue = queue.Queue()
    EVENT_QUEUES[build_id] = q

    def on_event(rec: dict):
        q.put(rec)

    def run():
        out = run_job(state, ARTIFACTS / build_id, on_event)
        with LOCK:
            BUILD_STATE[build_id] = out.to_dict()

    threading.Thread(target=run, daemon=True).start()
    return {"build_id": build_id}


@app.get("/api/builds/{build_id}")
def get_build(build_id: str):
    p = ARTIFACTS / build_id / "state.json"
    if not p.exists():
        raise HTTPException(status_code=404, detail="Build not found")
    return json.loads(p.read_text())


@app.get("/api/builds/{build_id}/events")
def stream_events(build_id: str):
    if build_id not in EVENT_QUEUES:
        raise HTTPException(status_code=404, detail="Build not found")

    def gen():
        q = EVENT_QUEUES[build_id]
        while True:
            item = q.get()
            yield f"event: {item['event']}\ndata: {json.dumps(item['data'])}\n\n"
            if item["event"] == "build_status" and item["data"].get("status") in {"SUCCESS", "FAILED"}:
                break

    return StreamingResponse(gen(), media_type="text/event-stream")


@app.get("/api/builds/{build_id}/download.zip")
def download_zip(build_id: str):
    z = ARTIFACTS / build_id / "bundle.zip"
    if not z.exists():
        import zipfile

        target = ARTIFACTS / build_id
        if not target.exists():
            raise HTTPException(status_code=404, detail="Build not found")
        with zipfile.ZipFile(z, "w") as zipf:
            for f in target.rglob("*"):
                if f.is_file():
                    zipf.write(f, f.relative_to(target))
    return FileResponse(z)
