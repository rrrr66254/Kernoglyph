from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Literal

BuildMode = Literal["fast", "enterprise"]
BuildStatus = Literal["QUEUED", "RUNNING", "FIXING", "SUCCESS", "FAILED"]


@dataclass
class AgentCard:
    agent_id: str
    name: str
    team: str
    role: str
    room: str
    status: str = "IDLE"
    task: str = ""


@dataclass
class Message:
    from_role: str
    to: list[str]
    topic: str
    body: str
    severity: str = "INFO"
    tags: list[str] = field(default_factory=list)


@dataclass
class FixRequest:
    from_lead: str
    to_team: str
    summary: str
    priority: str
    status: str = "OPEN"


@dataclass
class Meeting:
    meeting_id: str
    title: str
    participants: list[str]
    status: str
    created_at: str


@dataclass
class BuildState:
    build_id: str
    user_request: str
    mode: BuildMode
    deploy: str
    stack: str
    project_name: str
    status: BuildStatus = "QUEUED"
    agents_snapshot: dict[str, list[AgentCard]] = field(default_factory=dict)
    meetings: list[Meeting] = field(default_factory=list)
    messages: list[Message] = field(default_factory=list)
    fixes: list[FixRequest] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)
    deploy_result: str = ""

    def to_dict(self):
        return asdict(self)
