from ...state import KernoglyphState, LeadReview, MemberReport
from .common import run_lead_with_fix_gate, run_members_with_llm

LEAD = "Release Lead"
MEMBERS = ['Env Config Engineer', 'Rollback Strategist', 'Deployment Validator']


def run_members(state: KernoglyphState) -> list[MemberReport]:
    return run_members_with_llm(state, "release_eng", MEMBERS)


def run_lead(state: KernoglyphState, reports: list[MemberReport]) -> LeadReview:
    return run_lead_with_fix_gate(state, "release_eng", LEAD)
