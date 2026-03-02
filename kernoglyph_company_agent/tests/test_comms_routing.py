from pathlib import Path

from kernoglyph.comms import create_fix_request
from kernoglyph.graph import node_fix_confirm, node_fix_dispatch, route_fix_target, _resolve_fix
from kernoglyph.state import KernoglyphState


def test_fixrequest_routes_and_returns_to_requester_confirmation():
    state = KernoglyphState(
        request="x",
        mode="fast",
        stack="fastapi",
        deploy_target="none",
        dry_run=True,
        project_name="p",
        output_path=Path("workspace/p"),
    )
    req = create_fix_request(state, "QA Lead", "be", "Fix API mismatch", "high", ["build.log"], target_member="API Engineer")
    node_fix_dispatch(state)
    assert route_fix_target(state) == "fix_be"
    _resolve_fix(state, "be")
    assert req.status == "RESOLVED"
    node_fix_confirm(state)
    assert req.status == "CONFIRMED"
