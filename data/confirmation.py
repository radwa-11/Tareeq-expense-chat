from schemas import Expense
from conversation_manager import ConversationState


def confirm_expenses(
    state: ConversationState,
    confirmed: bool
) -> list[Expense]:

    if state.pending_reviews:
        raise ValueError(
            "Resolve all pending clarifications before confirmation."
        )

    if not state.ready_expenses:
        raise ValueError("There are no expenses ready for confirmation.")

    if not confirmed:
        return []

    return list(state.ready_expenses)