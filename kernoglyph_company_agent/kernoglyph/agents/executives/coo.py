from ...state import ChiefApproval, KernoglyphState


def run(state: KernoglyphState) -> ChiefApproval:
    required = ["security", "release_eng", "observability", "docs", "customer_success"]
    ok = all(state.lead_reviews.get(t) and state.lead_reviews[t].approved for t in required)
    return ChiefApproval(chief="COO", approved=ok, approval_notes="Operations org approved")
