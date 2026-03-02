from __future__ import annotations

import json
from urllib import request

from ...state import KernoglyphState, LeadReview, MemberReport


def _prompt_payload(state: KernoglyphState, team: str, role: str) -> str:
    return f"Request: {state.request}\nTeam: {team}\nRole: {role}\nMode: {state.mode}\nStack: {state.stack}\nReturn one concise delivery summary sentence."


def _local_open_model_summary(state: KernoglyphState, team: str, role: str) -> str | None:
    model = state.llm_model or "llama3.2:3b"
    body = {"model": model, "prompt": _prompt_payload(state, team, role), "stream": False}
    try:
        req = request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with request.urlopen(req, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        text = payload.get("response", "").strip()
        return text or None
    except Exception:
        return None


def _user_key_openai_summary(state: KernoglyphState, team: str, role: str) -> str | None:
    # IMPORTANT: only use externally when user explicitly provides key in CLI/API input.
    if not state.user_api_key:
        return None

    body = {
        "model": state.llm_model or "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a Kernoglyph team member."},
            {"role": "user", "content": _prompt_payload(state, team, role)},
        ],
        "temperature": 0,
    }
    try:
        req = request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {state.user_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        return payload["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def _llm_generate_summary(state: KernoglyphState, team: str, role: str) -> str:
    # Default behavior for basic users: local open model first, no API key required.
    local = _local_open_model_summary(state, team, role)
    if local:
        return local

    # External API only if user explicitly supplied key in input.
    ext = _user_key_openai_summary(state, team, role)
    if ext:
        return ext

    return f"{role} completed {state.stack} work"


def run_members_with_llm(state: KernoglyphState, team: str, members: list[str]) -> list[MemberReport]:
    return [MemberReport(team=team, role=m, summary=_llm_generate_summary(state, team, m)) for m in members]


def run_lead_with_fix_gate(state: KernoglyphState, team: str, lead: str) -> LeadReview:
    incoming = [r for r in state.fix_requests if r.to_team == team and r.status in {"OPEN", "IN_PROGRESS"}]
    approved = len(incoming) == 0
    note = f"{lead} approved" if approved else f"{lead} waiting on {len(incoming)} cross-team fixes"
    return LeadReview(team=team, approved=approved, approval_notes=note, requested_changes=[])
