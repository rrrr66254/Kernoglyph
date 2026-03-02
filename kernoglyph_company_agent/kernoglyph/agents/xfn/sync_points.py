from ...comms import create_fix_request, post_message
from ...state import KernoglyphState
from .review_checks import REQUIRED_CROSS_CHECKS


def xfn_preengineering_sync(state: KernoglyphState) -> KernoglyphState:
    post_message(
        state,
        from_role="CTO",
        to_roles=["PM Lead", "Design Lead"],
        topic="XFN_PreEngineering_Sync",
        body="Feasibility and requirement clarity review complete.",
        tags=["design", "api"],
    )
    if "unclear" in state.request.lower():
        create_fix_request(state, "PM Lead", "design", "Clarify UI ambiguity", "high", ["PRD.md"])
    return state


def xfn_engineering_sync(state: KernoglyphState) -> KernoglyphState:
    post_message(
        state,
        from_role="QA Lead",
        to_roles=["FE Lead", "BE Lead"],
        topic="XFN_Engineering_Sync",
        body="API contract and test coverage reviewed.",
        tags=["api", "qa"],
    )
    req = create_fix_request(
        state,
        "QA Lead",
        "be",
        "Ensure acceptance criteria endpoints are implemented",
        "medium",
        REQUIRED_CROSS_CHECKS,
    )
    state.lead_reviews.get("qa")
    return state


def xfn_predeploy_sync(state: KernoglyphState) -> KernoglyphState:
    reviewers = ["QA Lead", "DevOps Lead"] + (["Security Lead"] if state.mode == "enterprise" else [])
    post_message(
        state,
        from_role="DevOps Lead",
        to_roles=reviewers,
        topic="XFN_PreDeploy_Sync",
        body="Deployment readiness and env validation complete.",
        tags=["deploy", "ops"],
    )
    return state
