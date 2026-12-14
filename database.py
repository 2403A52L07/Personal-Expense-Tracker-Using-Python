"""SQLite database functions for the Personal Expense Tracker."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Any


def initialize_database(database_path: str | Path) -> None:
    """Create the database and expenses table when they do not exist."""
    path = Path(database_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
                category TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                expense_date TEXT NOT NULL
            )
            """
        )


def add_expense(
    database_path: str | Path,
    amount_paise: int,
    category: str,
    description: str,
    expense_date: str,
) -> int:
    """Save an expense and return its new ID."""
    with sqlite3.connect(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO expenses (amount_paise, category, description, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (amount_paise, category, description, expense_date),
        )
        return int(cursor.lastrowid)


def list_expenses(
    database_path: str | Path, month: str | None = None
) -> list[dict[str, Any]]:
    """Return expenses, optionally limited to a YYYY-MM month."""
    query = "SELECT id, amount_paise, category, description, expense_date FROM expenses"
    parameters: tuple[str, ...] = ()
    if month:
        query += " WHERE substr(expense_date, 1, 7) = ?"
        parameters = (month,)
    query += " ORDER BY expense_date DESC, id DESC"

    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(query, parameters).fetchall()
    return [dict(row) for row in rows]


def category_summary(
    database_path: str | Path, month: str | None = None
) -> list[dict[str, Any]]:
    """Return total spending grouped by category."""
    query = (
        "SELECT category, SUM(amount_paise) AS total_paise, COUNT(*) AS item_count "
        "FROM expenses"
    )
    parameters: tuple[str, ...] = ()
    if month:
        query += " WHERE substr(expense_date, 1, 7) = ?"
        parameters = (month,)
    query += " GROUP BY category ORDER BY total_paise DESC"

    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(query, parameters).fetchall()
    return [dict(row) for row in rows]


def delete_expense(database_path: str | Path, expense_id: int) -> bool:
    """Delete one expense. Return True only when a row was deleted."""
    with sqlite3.connect(database_path) as connection:
        cursor = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0


def export_expenses(database_path: str | Path, output_path: str | Path) -> int:
    """Export all saved expenses to a UTF-8 CSV file; return row count."""
    expenses = list_expenses(database_path)
    destination = Path(output_path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["ID", "Amount (INR)", "Category", "Description", "Date"])
        for expense in expenses:
            writer.writerow(
                [
                    expense["id"],
                    f'{expense["amount_paise"] / 100:.2f}',
                    expense["category"],
                    expense["description"],
                    expense["expense_date"],
                ]
            )
    return len(expenses)
