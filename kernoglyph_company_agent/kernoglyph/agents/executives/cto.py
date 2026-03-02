from ...state import ChiefApproval, KernoglyphState


def run(state: KernoglyphState) -> ChiefApproval:
    required = ["fe", "be", "qa", "devops"]
    ok = all(state.lead_reviews.get(t) and state.lead_reviews[t].approved for t in required)
    return ChiefApproval(chief="CTO", approved=ok, approval_notes="Engineering org approved")
