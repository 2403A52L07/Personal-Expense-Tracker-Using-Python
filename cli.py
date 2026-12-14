"""Command-line interface for the Personal Expense Tracker."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .database import (
    add_expense,
    category_summary,
    delete_expense,
    export_expenses,
    initialize_database,
    list_expenses,
)
from .validation import amount_to_paise, validate_date, validate_month

DEFAULT_DATABASE = Path.home() / ".expense_tracker" / "expenses.db"


def format_inr(amount_paise: int) -> str:
    return f"₹{amount_paise / 100:,.2f}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="A simple command-line expense tracker powered by Python and SQLite.",
    )
    parser.add_argument(
        "--db",
        default=str(DEFAULT_DATABASE),
        help=f"database file path (default: {DEFAULT_DATABASE})",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="add a new expense")
    add_parser.add_argument("--amount", required=True, help="amount in INR, e.g. 125.50")
    add_parser.add_argument("--category", required=True, help="category, e.g. Food")
    add_parser.add_argument("--description", default="", help="short note about the expense")
    add_parser.add_argument("--date", default=date.today().isoformat(), help="date in YYYY-MM-DD format")

    list_parser = commands.add_parser("list", help="list saved expenses")
    list_parser.add_argument("--month", help="filter by month in YYYY-MM format")

    summary_parser = commands.add_parser("summary", help="show spending totals by category")
    summary_parser.add_argument("--month", help="filter by month in YYYY-MM format")

    delete_parser = commands.add_parser("delete", help="delete an expense by ID")
    delete_parser.add_argument("--id", type=int, required=True, help="expense ID")

    export_parser = commands.add_parser("export", help="export expenses to a CSV file")
    export_parser.add_argument("--output", default="expenses.csv", help="CSV output path")
    return parser


def run(args: argparse.Namespace) -> int:
    database_path = Path(args.db).expanduser()
    initialize_database(database_path)

    if args.command == "add":
        amount_paise = amount_to_paise(args.amount)
        category = args.category.strip()
        if not category:
            raise ValueError("Category cannot be empty.")
        expense_date = validate_date(args.date)
        expense_id = add_expense(
            database_path,
            amount_paise,
            category,
            args.description.strip(),
            expense_date,
        )
        print(f"Expense added successfully. ID: {expense_id}")
        return 0

    if args.command == "list":
        month = validate_month(args.month) if args.month else None
        expenses = list_expenses(database_path, month)
        if not expenses:
            print("No expenses found.")
            return 0
        print(f"{'ID':<5} {'DATE':<12} {'CATEGORY':<18} {'AMOUNT':>12}  DESCRIPTION")
        print("-" * 78)
        for item in expenses:
            print(
                f"{item['id']:<5} {item['expense_date']:<12} "
                f"{item['category'][:18]:<18} {format_inr(item['amount_paise']):>12}  "
                f"{item['description']}"
            )
        return 0

    if args.command == "summary":
        month = validate_month(args.month) if args.month else None
        totals = category_summary(database_path, month)
        if not totals:
            print("No expenses found for this period.")
            return 0
        heading = f"Spending summary for {month}" if month else "Overall spending summary"
        print(heading)
        print("-" * len(heading))
        grand_total = 0
        for item in totals:
            grand_total += item["total_paise"]
            print(
                f"{item['category']:<22} {format_inr(item['total_paise']):>12} "
                f"({item['item_count']} item(s))"
            )
        print("-" * 38)
        print(f"{'TOTAL':<22} {format_inr(grand_total):>12}")
        return 0

    if args.command == "delete":
        if args.id <= 0:
            raise ValueError("Expense ID must be a positive integer.")
        if delete_expense(database_path, args.id):
            print(f"Expense {args.id} deleted.")
        else:
            print(f"No expense found with ID {args.id}.")
        return 0

    if args.command == "export":
        count = export_expenses(database_path, args.output)
        print(f"Exported {count} expense(s) to: {Path(args.output).expanduser().resolve()}")
        return 0

    raise ValueError("Unknown command.")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        raise SystemExit(run(args))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
