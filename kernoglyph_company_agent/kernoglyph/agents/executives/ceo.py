from ...state import ChiefApproval, KernoglyphState


def run(state: KernoglyphState) -> ChiefApproval:
    ok = all(v.approved for v in state.chief_approvals.values()) and state.qa_passed
    return ChiefApproval(chief="CEO", approved=ok, approval_notes="Launch approved" if ok else "Blocked pending approvals")
