from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Mode = Literal["fast", "enterprise"]
Stack = Literal["nextjs", "fastapi"]
DeployTarget = Literal["none", "vercel", "render", "docker"]
Severity = Literal["INFO", "WARN", "BLOCKER"]
FixStatus = Literal["OPEN", "IN_PROGRESS", "RESOLVED", "CONFIRMED"]
BuildStatus = Literal["QUEUED", "RUNNING", "FIXING", "SUCCESS", "FAILED", "CANCELED"]


@dataclass
class ActionItem:
    owner_role: str
    task: str
    priority: str
    status: str = "open"


@dataclass
class Message:
    id: str
    ts: str
    from_role: str
    to_roles: list[str]
    topic: str
    body: str
    severity: Severity
    tags: list[str] = field(default_factory=list)
    action_items: list[ActionItem] = field(default_factory=list)
    related_files: list[str] = field(default_factory=list)


@dataclass
class FixRequest:
    id: str
    from_lead: str
    to_team: str
    target_member: str | None
    issue_summary: str
    evidence: list[str]
    priority: str
    status: FixStatus = "OPEN"


@dataclass
class ChangeRequest:
    owner: str
    task: str
    priority: str = "medium"


@dataclass
class MemberReport:
    team: str
    role: str
    summary: str
    artifacts: list[str] = field(default_factory=list)


@dataclass
class LeadReview:
    team: str
    approved: bool
    approval_notes: str
    requested_changes: list[ChangeRequest] = field(default_factory=list)
    outgoing_fixrequests: list[FixRequest] = field(default_factory=list)


@dataclass
class ChiefApproval:
    chief: str
    approved: bool
    approval_notes: str


@dataclass
class BuildTimelineEvent:
    ts: str
    stage: str
    detail: str
    approved: bool | None = None


@dataclass
class CommandRecord:
    ts: str
    cmd: str
    returncode: int
    output: str


@dataclass
class TestRecord:
    ts: str
    kind: str
    status: str
    summary: str


@dataclass
class MeetingRecord:
    ts: str
    name: str
    participants: list[str]
    notes: str


@dataclass
class CEOChangeOrder:
    title: str
    requested_changes: list[str]
    impacted_teams: list[str]
    mode_recommendation: str
    risks: list[str]
    estimated_scope: str


@dataclass
class KernoglyphState:
    request: str
    mode: Mode
    stack: Stack
    deploy_target: DeployTarget
    dry_run: bool
    project_name: str
    output_path: Path
    build_id: str = ""
    parent_build_id: str | None = None
    build_status: BuildStatus = "QUEUED"
    docs: list[str] = field(default_factory=list)
    messages: list[Message] = field(default_factory=list)
    fix_requests: list[FixRequest] = field(default_factory=list)
    current_fix_request_id: str | None = None
    member_reports: dict[str, list[MemberReport]] = field(default_factory=dict)
    lead_reviews: dict[str, LeadReview] = field(default_factory=dict)
    chief_approvals: dict[str, ChiefApproval] = field(default_factory=dict)
    timeline: list[BuildTimelineEvent] = field(default_factory=list)
    command_log: list[CommandRecord] = field(default_factory=list)
    tests: list[TestRecord] = field(default_factory=list)
    meetings: list[MeetingRecord] = field(default_factory=list)
    chat_messages: list[dict] = field(default_factory=list)
    change_orders: list[CEOChangeOrder] = field(default_factory=list)
    qa_passed: bool = False
    qa_iterations: int = 0
    build_logs: list[str] = field(default_factory=list)
    deploy_notes: str = ""
    handoff_summary: str = ""
    user_api_key: str | None = None
    llm_model: str = "llama3.2:3b"

    @classmethod
    def model_validate(cls, data: object) -> "KernoglyphState":
        return data if isinstance(data, cls) else cls(**data)  # type: ignore[arg-type]
