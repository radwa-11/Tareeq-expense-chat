from dataclasses import dataclass

from schemas import Expense, ExpenseReview, ValidationReport


@dataclass
class ConversationState:
    ready_expenses: list[Expense]
    pending_reviews: list[ExpenseReview]


def start_conversation(report: ValidationReport) -> ConversationState:
    return ConversationState(
        ready_expenses=list(report.ready_expenses),
        pending_reviews=list(report.clarification_required),
    )