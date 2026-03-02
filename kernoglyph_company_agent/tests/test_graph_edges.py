from pathlib import Path

from kernoglyph.graph import route_mode_after_cto
from kernoglyph.state import KernoglyphState


def _state(mode: str):
    return KernoglyphState(
        request="x",
        mode=mode,
        stack="fastapi",
        deploy_target="none",
        dry_run=True,
        project_name="p",
        output_path=Path("workspace/p"),
    )


def test_fast_mode_skips_enterprise_coo_nodes():
    assert route_mode_after_cto(_state("fast")) == "xfn_eng"
    assert route_mode_after_cto(_state("enterprise")) == "coo"
