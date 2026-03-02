from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .models import BuildState, FixRequest, Meeting, Message


def _ts():
    return datetime.now(timezone.utc).isoformat()


def run_build_pipeline(state: BuildState, emit):
    state.status = "RUNNING"
    emit("build_status", {"status": state.status})

    # XFN pre-engineering meeting
    meet = Meeting(meeting_id=f"m-{state.build_id}-1", title="XFN_PreEngineering_Sync", participants=["PM Lead", "Design Lead", "CTO"], status="ACTIVE", created_at=_ts())
    state.meetings.append(meet)
    emit("meeting_update", meet.__dict__)
    emit("message", Message(from_role="CTO", to=["PM", "Design"], topic="Feasibility", body="Cross review in progress").__dict__)
    meet.status = "CLOSED"
    emit("meeting_update", meet.__dict__)

    # Engineering sync + fix
    meet2 = Meeting(meeting_id=f"m-{state.build_id}-2", title="XFN_Engineering_Sync", participants=["FE Lead", "BE Lead", "QA Lead"], status="ACTIVE", created_at=_ts())
    state.meetings.append(meet2)
    emit("meeting_update", meet2.__dict__)
    fix = FixRequest(from_lead="QA Lead", to_team="BE", summary="API contract mismatch", priority="high")
    state.fixes.append(fix)
    emit("fix_request", fix.__dict__)
    meet2.status = "CLOSED"
    emit("meeting_update", meet2.__dict__)

    # Fake build logs
    emit("build_log", {"step": "qa", "stdout": "running deterministic checks", "stderr": ""})

    state.status = "SUCCESS"
    emit("build_status", {"status": state.status})

    return state
