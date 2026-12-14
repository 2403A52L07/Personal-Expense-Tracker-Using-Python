# Personal Expense Tracker (Python + SQLite)

A command-line application for recording daily expenses, viewing spending history, checking category-wise totals, deleting records, and exporting data to CSV.

This project uses only the Python standard library. SQLite stores the expenses locally, so no internet connection, account, API key, or external dataset is needed.

## Features

- Add an expense with amount, category, description, and date.
- List all expenses or filter by month.
- View category-wise totals and a grand total.
- Delete an expense using its ID.
- Export saved expenses to a CSV file that can be opened in Excel.
- Validate dates and amounts; store money as paise to avoid floating-point rounding issues.
- Run automated unit tests.

## Requirements

- Python 3.10 or newer
- No third-party Python packages

Check your Python version:

```bash
python --version
```

On some systems, use `python3` instead of `python`.

## Setup

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run the application commands below. No installation step is required.

The database is created automatically at `~/.expense_tracker/expenses.db` the first time you run the application. You can choose another database with the global `--db` option.

## How to use

### 1. Add an expense

```bash
python main.py add --amount 250.50 --category Food --description "Lunch" --date 2026-12-14
```

The date is optional. When omitted, the current date is used.

### 2. View all expenses

```bash
python main.py list
```

### 3. View expenses for one month

```bash
python main.py list --month 2026-12
```

### 4. View the spending summary

```bash
python main.py summary
```

For one month:

```bash
python main.py summary --month 2026-12
```

### 5. Delete an expense

Use the ID shown in the list:

```bash
python main.py delete --id 1
```

### 6. Export expenses to CSV

```bash
python main.py export --output expenses.csv
```

### Use a custom database file

Place the global `--db` option before the command:

```bash
python main.py --db ./my_expenses.db add --amount 99.50 --category Shopping
python main.py --db ./my_expenses.db list
```

## Run tests

From the project root:

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary database and do not change your personal expense records.

## Project structure

```text
Personal-Expense-Tracker/
├── expense_tracker/
│   ├── __init__.py
│   ├── cli.py
│   ├── database.py
│   └── validation.py
├── tests/
│   └── test_expense_tracker.py
├── .gitignore
├── LICENSE
├── main.py
├── README.md
└── requirements.txt
```

## Concepts demonstrated

Python functions and modules, command-line argument parsing, input validation, exception handling, SQLite database operations (CRUD), SQL aggregation, CSV file handling, `Decimal` for accurate currency input, and unit testing.

## Limitations and possible improvements

This is a local, single-user command-line project. It does not include user login, cloud synchronization, or a graphical interface. Possible future additions include a web dashboard, charts, budget limits, and recurring expenses.

## Author

Add your name and contact details here before publishing the repository.
