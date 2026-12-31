# Tareeq expense chat

Technicians type what they paid or attach a receipt photo. Gemini extracts the
expenses, the technician confirms them, and Finance sees them on the
"Saved expenses" page.

## Problem

Current workflow:

1. A technician sends an expense through chat.
2. An admin reads the message or receipt manually.
3. The admin extracts the expense information.
4. The admin types the information into Excel.

Problems: slow, manual work and missing expenses.

## Proposed workflow

1. The technician sends text or uploads a receipt image.
2. AI extracts the expense information.
3. The application validates the extracted information.
4. If information is unclear, it asks the technician.
5. If information is valid, it saves it.
6. The admin views all saved expenses.

**Goal:** reliable automatic expense tracking.

## Functional requirements

| Requirement | Description |
|---|---|
| Chat interface | Accept text messages |
| Image upload | Accept receipt images |
| AI extraction | Extract structured expense data |
| Multiple expenses | Handle multiple expenses in one message |
| Validation | Check missing or uncertain information |
| Clarification | Ask the technician for clarification |
| Storage | Save confirmed expenses |
| Dashboard | Display saved expenses |

## Non-functional requirements

- **Accuracy:** never invent an expense amount.
- **Error handling:** show understandable error messages.
- **Retry mechanism:** retry temporary model/API failures.
- **Data integrity:** don't save incomplete or unconfirmed expenses.
- **Persistence:** expenses shouldn't disappear when Streamlit reruns or restarts.

## Run

Needs [uv](https://docs.astral.sh/uv/) and a Gemini API key from https://aistudio.google.com/apikey

Create a `.env` file in the project folder (not committed):

```
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-3.5-flash-lite
```

```bash
uv sync
uv run streamlit run app.py
```

## Flow

1. `pages/pages/1_Chat.py` collects the text and receipt images.
2. `src/extractor.py` sends them with `src/prompts.py` to Gemini, which answers
   in the shape defined in `src/schemas.py`.
3. `src/validator.py` checks each expense. If anything is unclear, the app asks
   and saves nothing.
4. The technician presses "Confirm and save" (`data/confirmation.py`).
5. `data/database.py` saves to `data/expenses.db`. Receipt photos go to
   `receipts/`, named with the submission id.

## Saved for each expense

Technician name or ID, category, amount, currency, description, expense date
(if given), source (text or image), submission id and time saved.

