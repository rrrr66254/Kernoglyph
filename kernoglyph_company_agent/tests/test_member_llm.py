from pathlib import Path

from kernoglyph.agents.teams.fe import run_members
from kernoglyph.state import KernoglyphState


def _state(**kwargs):
    base = dict(
        request="build",
        mode="fast",
        stack="nextjs",
        deploy_target="none",
        dry_run=True,
        project_name="p",
        output_path=Path("workspace/p"),
    )
    base.update(kwargs)
    return KernoglyphState(**base)


def test_member_llm_fallback_without_user_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "SHOULD_NOT_BE_USED")
    reports = run_members(_state())
    assert len(reports) == 3
    assert all("completed" in r.summary for r in reports)


def test_member_llm_accepts_user_provided_key_field():
    # network call may fail in test env; we just ensure it still returns safe summary
    reports = run_members(_state(user_api_key="dummy-user-key", llm_model="gpt-4o-mini"))
    assert len(reports) == 3
    assert all(isinstance(r.summary, str) and r.summary for r in reports)
