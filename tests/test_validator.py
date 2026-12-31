from schemas import Expense, ExtractionResult
from validator import validate_extraction
import datetime

result = ExtractionResult(
    expenses=[
        Expense(
            category="fuel",
            amount=120,
            currency="EGP",
            expense_date=None,
            description="Fuel"
        ),

        Expense(
            category="parking",
            amount=50,
            currency="EGP",
            expense_date=None,
            description="Parking"
        ),

        Expense(
            category="meals",
            amount=None,
            currency="EGP",
            expense_date=None,
            description="Lunch with client"
        )
    ]
)

report = validate_extraction(result)

print("Ready:", len(report.ready_expenses))

print(
    "Needs clarification:",
    len(report.clarification_required)
)

for item in report.clarification_required:
    print(item.clarification_question)

report = validate_extraction(result)

print(report.model_dump())








