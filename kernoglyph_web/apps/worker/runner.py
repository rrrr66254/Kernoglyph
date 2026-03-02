from __future__ import annotations

import json
from pathlib import Path

from kernoglyph_core import BuildState, build_agents_snapshot, run_build_pipeline


def run_job(state: BuildState, artifact_root: Path, on_event):
    artifact_root.mkdir(parents=True, exist_ok=True)
    events_file = artifact_root / "event_log.jsonl"

    def emit(kind: str, payload: dict):
        rec = {"event": kind, "data": payload}
        with events_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        on_event(rec)

    state.agents_snapshot = build_agents_snapshot(state.mode)
    emit("agent_snapshot", {"rooms": {k: [a.__dict__ for a in v] for k, v in state.agents_snapshot.items()}})
    state = run_build_pipeline(state, emit)

    (artifact_root / "state.json").write_text(json.dumps(state.to_dict(), indent=2), encoding="utf-8")
    return state
