from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from .state import ActionItem, BuildTimelineEvent, CommandRecord, FixRequest, KernoglyphState, MeetingRecord, Message, TestRecord


def now_ts() -> str:
    return datetime.now(timezone.utc).isoformat()


def add_timeline(state: KernoglyphState, stage: str, detail: str, approved: bool | None = None) -> None:
    state.timeline.append(BuildTimelineEvent(ts=now_ts(), stage=stage, detail=detail, approved=approved))


def add_command(state: KernoglyphState, cmd: str, returncode: int, output: str) -> None:
    state.command_log.append(CommandRecord(ts=now_ts(), cmd=cmd, returncode=returncode, output=output))


def add_test(state: KernoglyphState, kind: str, status: str, summary: str) -> None:
    state.tests.append(TestRecord(ts=now_ts(), kind=kind, status=status, summary=summary))


def add_meeting(state: KernoglyphState, name: str, participants: list[str], notes: str) -> None:
    state.meetings.append(MeetingRecord(ts=now_ts(), name=name, participants=participants, notes=notes))


def post_message(
    state: KernoglyphState,
    *,
    from_role: str,
    to_roles: list[str],
    topic: str,
    body: str,
    severity: str = "INFO",
    tags: list[str] | None = None,
    action_items: list[ActionItem] | None = None,
    related_files: list[str] | None = None,
) -> Message:
    msg = Message(
        id=str(uuid4()),
        ts=now_ts(),
        from_role=from_role,
        to_roles=to_roles,
        topic=topic,
        body=body,
        severity=severity,  # type: ignore[arg-type]
        tags=tags or [],
        action_items=action_items or [],
        related_files=related_files or [],
    )
    state.messages.append(msg)
    return msg


def create_fix_request(
    state: KernoglyphState,
    from_lead: str,
    to_team: str,
    issue_summary: str,
    priority: str,
    evidence: list[str],
    target_member: str | None = None,
) -> FixRequest:
    req = FixRequest(
        id=str(uuid4()),
        from_lead=from_lead,
        to_team=to_team,
        target_member=target_member,
        issue_summary=issue_summary,
        evidence=evidence,
        priority=priority,
    )
    state.fix_requests.append(req)
    return req


def next_open_fix_request(state: KernoglyphState) -> FixRequest | None:
    for req in state.fix_requests:
        if req.status in {"OPEN", "IN_PROGRESS", "RESOLVED"}:
            return req
    return None
