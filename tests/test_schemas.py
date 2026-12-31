from schemas import Expense, ExtractionResult
import datetime

# Test 1: One expense
result1 = ExtractionResult(
    expenses=[
        Expense(
            category="fuel",
            amount=120,
            currency="EGP",
            description="Fuel"
        )
    ]
)

#print(result1.model_dump())

print(result1.model_dump_json(indent=2))
print("================================")

# Test 2: Multiple expenses

result2 = ExtractionResult(
    expenses=[
        Expense(
            category="fuel",
            amount=120,
            currency="EGP",
            description="Fuel",
            expense_date = datetime.date(2026, 12, 31)
            
        ),

        Expense(
            category="parking",
            amount=50,
            currency="EGP",
            description="Parking"
        )
    ]
)

#print(result2.model_dump())
print(result2.model_dump_json(indent=2))

print('================================')
# Test 3: Missing amount

result3 = ExtractionResult(
    expenses=[
        Expense(
            category="fuel",
            amount=None,
            currency="EGP",
            description="Fuel"
        )
    ],
    needs_clarification=True,
    clarification_question="How much did you pay for fuel?"
)

#print(result3.model_dump())
print(result3.model_dump_json(indent=2))