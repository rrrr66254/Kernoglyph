from pathlib import Path

from kernoglyph.agents.xfn.sync_points import xfn_engineering_sync, xfn_preengineering_sync
from kernoglyph.state import KernoglyphState


def _state(request: str = "normal request"):
    return KernoglyphState(
        request=request,
        mode="enterprise",
        stack="fastapi",
        deploy_target="none",
        dry_run=True,
        project_name="p",
        output_path=Path("workspace/p"),
    )


def test_xfn_sync_nodes_run_and_generate_fixrequests():
    state = _state("unclear auth requirements")
    xfn_preengineering_sync(state)
    xfn_engineering_sync(state)
    assert any(m.topic == "XFN_PreEngineering_Sync" for m in state.messages)
    assert any(m.topic == "XFN_Engineering_Sync" for m in state.messages)
    assert len(state.fix_requests) >= 1
