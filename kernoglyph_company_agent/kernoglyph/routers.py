from __future__ import annotations

import re

from .state import DeployTarget, Mode, Stack

ENTERPRISE_KEYWORDS = {"enterprise", "production-grade", "security", "compliance", "soc2", "hipaa", "thorough"}


def infer_mode(request: str, selected: str | None = None) -> Mode:
    if selected and selected != "auto":
        return selected  # type: ignore[return-value]
    lower = request.lower()
    return "enterprise" if any(k in lower for k in ENTERPRISE_KEYWORDS) else "fast"


def infer_stack(request: str) -> Stack:
    lower = request.lower()
    return "nextjs" if any(k in lower for k in ["next.js", "nextjs", "frontend", "dashboard"]) else "fastapi"


def slugify_project_name(request: str) -> str:
    tokenized = re.sub(r"[^a-zA-Z0-9]+", "-", request.lower()).strip("-")
    return (tokenized[:40] or "kernoglyph-project")


def infer_deploy_target(request: str, selected: str | None = None) -> DeployTarget:
    if selected and selected != "auto":
        return selected  # type: ignore[return-value]
    lower = request.lower()
    if "vercel" in lower:
        return "vercel"
    if "render" in lower:
        return "render"
    if "docker" in lower:
        return "docker"
    return "none"
