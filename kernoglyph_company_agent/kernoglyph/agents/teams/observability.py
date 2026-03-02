from ...state import KernoglyphState, LeadReview, MemberReport
from .common import run_lead_with_fix_gate, run_members_with_llm

LEAD = "Reliability Lead"
MEMBERS = ['Logging Engineer', 'Monitoring Engineer', 'Failure Simulation Engineer']


def run_members(state: KernoglyphState) -> list[MemberReport]:
    return run_members_with_llm(state, "observability", MEMBERS)


def run_lead(state: KernoglyphState, reports: list[MemberReport]) -> LeadReview:
    return run_lead_with_fix_gate(state, "observability", LEAD)
