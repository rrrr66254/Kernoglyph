from pathlib import Path

from kernoglyph.graph import build_graph
from kernoglyph.state import KernoglyphState


def test_build_evidence_files_written():
    state = KernoglyphState(
        request="Build simple API",
        mode="fast",
        stack="fastapi",
        deploy_target="none",
        dry_run=True,
        project_name="evidence-test",
        output_path=Path(__file__).resolve().parents[1] / "workspace" / "evidence-test",
    )
    out = build_graph().invoke(state)
    out = KernoglyphState.model_validate(out)
    artifacts = Path(__file__).resolve().parents[1] / "artifacts" / out.build_id
    assert (artifacts / "event_log.jsonl").exists()
    assert (artifacts / "command_log.json").exists()
    assert (artifacts / "test_report.json").exists()
    assert (out.output_path / "docs" / "kernoglyph" / "BUILD_EVIDENCE.md").exists()
