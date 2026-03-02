from ...state import ChiefApproval, KernoglyphState


def run(state: KernoglyphState) -> ChiefApproval:
    required = ["marketing", "pm", "design"]
    ok = all(state.lead_reviews.get(t) and state.lead_reviews[t].approved for t in required)
    return ChiefApproval(chief="CPO", approved=ok, approval_notes="Product org approved")
