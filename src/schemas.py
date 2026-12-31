from pydantic import BaseModel, Field
from typing import Literal, Optional
import datetime

class Expense(BaseModel):
    amount: Optional[float] = Field(description="Null if not certain")
    currency: str
    category: Literal["fuel", "parking", "spare_parts", "meals", "other"]
    description: str
    expense_date: datetime.date | None = Field(
    default=None,
    description="ISO date (YYYY-MM-DD) if present, otherwise null",
)


class ExtractionResult(BaseModel):
    expenses: list[Expense]

    needs_clarification: bool = False

    clarification_question: str | None = None    


class ExpenseReview(BaseModel):
    expense: Expense

    status: Literal[
        "ready_for_confirmation",
        "needs_clarification"
    ]

    issues: list[str] = Field(default_factory=list)

    clarification_question: str | None = None


class ValidationReport(BaseModel):
    ready_expenses: list[Expense] = Field(default_factory=list)
    clarification_required: list[ExpenseReview] = Field(
        default_factory=list
    )
