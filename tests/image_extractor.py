from extractor import extract_expenses


result = extract_expenses(
    message="Please extract the expense from this receipt.",
    image_path="D:\\expenses\\receipts\\test-receipt-clear.png"
)

print(result.model_dump())
print('================================')
result2 = extract_expenses(
    message="Please extract the expense from this receipt.",
    image_path="D:\\expenses\\receipts\\test-receipt-smudged.png"
)
print(result2.model_dump())