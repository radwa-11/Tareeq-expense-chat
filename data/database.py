import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone

from schemas import Expense


DB_PATH = Path("data/expenses.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    submission_id TEXT NOT NULL,
                    expense_index INTEGER NOT NULL,
                    technician_id TEXT,
                    category TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    description TEXT,
                    expense_date TEXT,
                    source_type TEXT,
                    created_at TEXT NOT NULL,

                    UNIQUE(submission_id, expense_index)
                )
            """)


def save_confirmed_expenses(
    expenses: list[Expense],
    submission_id: str,
    technician_id: str | None = None,
    source_type: str | None = None
) -> int:

    if not expenses:
        raise ValueError("No confirmed expenses to save.")

    if not submission_id.strip():
        raise ValueError("submission_id cannot be empty.")

    for expense in expenses:
        if expense.amount is None or expense.amount <= 0:
            raise ValueError("Cannot save an expense with an invalid amount.")

        if not expense.currency:
            raise ValueError("Cannot save an expense without a currency.")

    created_at = datetime.now(timezone.utc).isoformat()

    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.executemany("""
                INSERT OR IGNORE INTO expenses (
                    submission_id,
                    expense_index,
                    technician_id,
                    category,
                    amount,
                    currency,
                    description,
                    expense_date,
                    source_type,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                (
                    submission_id,
                    index,
                    technician_id,
                    expense.category,
                    str(expense.amount),
                    expense.currency,
                    expense.description,
                    expense.expense_date,
                    source_type,
                    created_at
                )
                for index, expense in enumerate(expenses)
            ])

            return cursor.rowcount


def get_all_expenses():
    with closing(get_connection()) as conn:
        conn.row_factory = sqlite3.Row

        return [
            dict(row)
            for row in conn.execute("""
                SELECT *
                FROM expenses
                ORDER BY created_at DESC
            """).fetchall()
        ]