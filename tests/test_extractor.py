from extractor import extract_expenses


test_cases = [
    # Test 1: Single expense
    "دفعت 120 جنيه بنزين",

    # Test 2: Multiple expenses
    "دفعت 120 جنيه بنزين و50 جنيه parking",

    # Test 3: English message
    "I paid 200 EGP for spare parts",

    # Test 4: Missing amount
    "دفعت فلوس بنزين",

    # Test 5: Ambiguous amount
    "دفعت حوالي 100 أو 150 جنيه للوجبة"
]


for i, message in enumerate(test_cases, start=1):

    print(f"\n{'='*40}")
    print(f"TEST {i}: {message}")

    try:
        result = extract_expenses(message=message)

        print(result.model_dump())

    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")