from uuid import uuid4

from schemas import Expense
from conversation_manager import ConversationState
from confirmation import confirm_expenses
from database import (
    initialize_database,
    save_confirmed_expenses,
    get_all_expenses
)


def test_data_operations():

    # 1. Create sample expenses
    expenses = [
        Expense(
            category="fuel",
            amount=120,
            currency="EGP",
            description="Fuel for company vehicle"
        ),
        Expense(
            category="parking",
            amount=50,
            currency="EGP",
            description="Parking fee"
        )
    ]

    # 2. Create conversation state
    state = ConversationState(
        ready_expenses=expenses,
        pending_reviews=[]
    )

    # 3. Test confirmation
    confirmed = confirm_expenses(state, confirmed=True)

    assert len(confirmed) == 2
    print("Confirmation test: SUCCESS")

    # 4. Initialize database
    initialize_database()

    # 5. Save confirmed expenses
    submission_id = str(uuid4())

    saved_count = save_confirmed_expenses(
        expenses=confirmed,
        submission_id=submission_id,
        technician_id="TECH-001",
        source_type="text"
    )

    assert saved_count == 2
    print("Database save test: SUCCESS")

    # 6. Test duplicate prevention
    duplicate_count = save_confirmed_expenses(
        expenses=confirmed,
        submission_id=submission_id,
        technician_id="TECH-001",
        source_type="text"
    )

    assert duplicate_count == 0
    print("Duplicate prevention test: SUCCESS")

    # 7. Retrieve saved expenses
    saved_expenses = get_all_expenses()

    print("\nSaved expenses:")
    for expense in saved_expenses:
        print(expense)


if __name__ == "__main__":
    test_data_operations()