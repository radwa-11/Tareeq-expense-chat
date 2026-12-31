import math
from schemas import (
    Expense,
    ExpenseReview,
    ExtractionResult,
    ValidationReport,
)


def validate_expense(expense: Expense) -> ExpenseReview:
    issues: list[str] = []

    # Rule 1: Check amount
    if expense.amount is None:
        issues.append("Expense amount is missing.")
    elif not math.isfinite(expense.amount) or expense.amount <= 0:
        issues.append("Expense amount must be positive and finite.")

    # Rule 2: Normalize & check currency
    currency = (expense.currency or "").strip().upper()
    if not currency:
        issues.append("Expense currency is missing.")
    elif len(currency) != 3 or not currency.isalpha():
        issues.append("Currency must be a valid three-letter code.")
    else:
        expense.currency = currency

    # Rule 3: Optional completeness checks (adjust to your product rules)
    if not expense.description or not expense.description.strip():
        issues.append("Expense description is missing.")

    # Rule 4: Decide status
    if issues:
        question = "Please clarify: " + " ".join(issues)
        return ExpenseReview(
            expense=expense,
            status="needs_clarification",
            issues=issues,
            clarification_question=question,
        )

    return ExpenseReview(
        expense=expense,
        status="ready_for_confirmation",
        issues=[],
        clarification_question=None,
    )


def validate_extraction(result: ExtractionResult) -> ValidationReport:
    ready_expenses: list[Expense] = []
    clarification_required: list[ExpenseReview] = []

    for expense in result.expenses:
        review = validate_expense(expense)
        if review.status == "ready_for_confirmation":
            ready_expenses.append(expense)
        else:
            clarification_required.append(review)

    return ValidationReport(
        ready_expenses=ready_expenses,
        clarification_required=clarification_required,
    )