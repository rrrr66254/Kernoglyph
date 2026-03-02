from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Kernoglyph API")

items: dict[int, dict] = {}
build_status: dict[str, str] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/items/{item_id}")
def upsert_item(item_id: int, payload: dict):
    items[item_id] = payload
    return {"item_id": item_id, "payload": payload}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    return items.get(item_id, {})


def _artifact_root(build_id: str) -> Path:
    return Path("artifacts") / build_id


def _read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


@app.get("/api/builds/{build_id}/testing")
def get_build_testing(build_id: str):
    root = _artifact_root(build_id)
    timeline = _read_jsonl(root / "event_log.jsonl")
    commands = _read_json(root / "command_log.json", [])
    tests = _read_json(root / "test_report.json", [])
    fixes = _read_json(root / "fix_log.json", [])
    meetings = _read_json(root / "meeting_log.json", [])
    artifacts = [str(p.name) for p in root.glob("*")]
    return {
        "timeline": timeline,
        "commands": commands,
        "tests": tests,
        "fixes": fixes,
        "meetings": meetings,
        "artifacts": artifacts,
    }


class ChatIn(BaseModel):
    message: str


def _is_terminal(status: str) -> bool:
    return status in {"SUCCESS", "FAILED", "CANCELED"}


@app.get("/api/builds/{build_id}/chat")
def get_chat(build_id: str):
    root = _artifact_root(build_id)
    return {"messages": _read_json(root / "chat.json", [])}


@app.post("/api/builds/{build_id}/chat")
def post_chat(build_id: str, payload: ChatIn):
    root = _artifact_root(build_id)
    status = build_status.get(build_id, "RUNNING")
    if not _is_terminal(status):
        raise HTTPException(status_code=409, detail={"error": "Chat unlocks when build is complete."})

    thread = _read_json(root / "chat.json", [])
    thread.append({"role": "user", "content": payload.message})
    response = {
        "role": "ceo",
        "content": "CHANGE_ORDER: Improve scope with enterprise validation. Reply 'Proceed' to trigger child build."
        if "change" in payload.message.lower() or "proceed" in payload.message.lower()
        else "CEO: I recommend reviewing /testing and selecting a targeted change request.",
    }
    thread.append(response)
    root.mkdir(parents=True, exist_ok=True)
    (root / "chat.json").write_text(json.dumps(thread, indent=2), encoding="utf-8")
    if "proceed" in payload.message.lower():
        child = {"parent_build_id": build_id, "request": payload.message}
        history = _read_json(root / "change_orders.json", [])
        history.append(child)
        (root / "change_orders.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    return {"messages": thread}


@app.get("/api/builds/{build_id}/ceo-summary")
def get_ceo_summary(build_id: str):
    status = build_status.get(build_id, "RUNNING")
    if not _is_terminal(status):
        raise HTTPException(status_code=409, detail={"error": "Summary will appear after build completes."})
    return _read_json(_artifact_root(build_id) / "ceo_summary.json", {})
