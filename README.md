# Personal Expense Manager

A command-line personal finance application built with Python and SQLite. It helps users record income and expenses, review monthly spending, manage category budgets, and exchange data through CSV files.

## Features

- Add income and expense transactions with dates, categories, and notes.
- Store records persistently in SQLite.
- View all transactions.
- Generate monthly summaries with income, expenses, balance, and category breakdown.
- Set monthly spending limits for categories and check budget status.
- Delete a transaction by its ID.
- Import and export transactions using CSV.
- Validate amounts and dates, handle errors, and write application logs.
- Automated unit tests for core business logic.

## Technologies and Python concepts

- Python 3.10+
- Object-oriented design and modular packages
- Classes, dataclasses, enums, functions, and type hints
- Lists, dictionaries, comprehensions, and sorting
- SQLite and parameterized SQL queries
- File handling and CSV processing
- `Decimal` for reliable monetary calculations
- Date/time handling
- Exception handling and custom validation
- Context managers
- Logging
- Unit testing with `unittest`
- Command-line arguments with `argparse`

## Project structure

```text
python_expense_manager/
├── expense_manager/
│   ├── __init__.py
│   ├── models.py
│   ├── database.py
│   ├── repository.py
│   ├── services.py
│   └── cli.py
├── tests/
│   └── test_services.py
├── main.py
└── README.md
```

## Requirements

Python 3.10 or newer. The application uses only Python's standard library; no external packages are required.

## Run the application

Open a terminal in the project folder.

Add an expense:

```bash
python main.py add expense 150.50 Food --note "Lunch"
```

Add income:

```bash
python main.py add income 12000 Salary --note "Monthly salary"
```

List transactions:

```bash
python main.py list
```

Show the current month's summary:

```bash
python main.py summary
```

Show a specific month:

```bash
python main.py summary --month 12 --year 2026
```

Set a monthly budget:

```bash
python main.py budget Food 2500
```

Check budgets:

```bash
python main.py budget-status
```

Delete a transaction:

```bash
python main.py delete 1
```

Export records:

```bash
python main.py export data/transactions.csv
```

Import records:

```bash
python main.py import data/transactions.csv
```

Use a separate database file:

```bash
python main.py --db data/my_finances.db list
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Example workflow

```bash
python main.py add income 15000 Salary
python main.py add expense 300 Food
python main.py add expense 500 Transport
python main.py budget Food 2500
python main.py summary
python main.py budget-status
```

## Design notes

The application separates responsibilities into modules:

- `models.py` defines the transaction data model.
- `database.py` manages SQLite connections and database initialization.
- `repository.py` contains database operations.
- `services.py` implements validation, summaries, budgets, and CSV operations.
- `cli.py` handles user commands and presentation.

This separation makes the code easier to test, maintain, and extend.

## Possible future improvements

- Add a graphical interface.
- Add recurring transactions.
- Add charts and monthly trend comparisons.
- Add user accounts and authentication.
- Add automated recurring budget alerts.
