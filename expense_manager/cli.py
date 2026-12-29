import argparse
import logging
from datetime import date
from decimal import Decimal
from .database import Database
from .models import TransactionType
from .repository import TransactionRepository, BudgetRepository
from .services import ExpenseService


def build_service(db_path: str) -> ExpenseService:
    db = Database(db_path)
    return ExpenseService(TransactionRepository(db), BudgetRepository(db))


def print_money(value: Decimal) -> str:
    return f"{value:,.2f}"


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="expense-manager",
        description="A command-line personal finance and expense tracker."
    )
    parser.add_argument("--db", default="expenses.db", help="SQLite database file")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add an income or expense")
    add.add_argument("type", choices=["income", "expense"])
    add.add_argument("amount")
    add.add_argument("category")
    add.add_argument("--note", default="")
    add.add_argument("--date", default=date.today().isoformat())

    sub.add_parser("list", help="List all transactions")

    summary = sub.add_parser("summary", help="Show monthly summary")
    summary.add_argument("--month", type=int, default=date.today().month)
    summary.add_argument("--year", type=int, default=date.today().year)

    budget = sub.add_parser("budget", help="Set a monthly category budget")
    budget.add_argument("category")
    budget.add_argument("limit")

    status = sub.add_parser("budget-status", help="Compare spending with budgets")
    status.add_argument("--month", type=int, default=date.today().month)
    status.add_argument("--year", type=int, default=date.today().year)

    delete = sub.add_parser("delete", help="Delete a transaction by ID")
    delete.add_argument("id", type=int)

    export = sub.add_parser("export", help="Export transactions to CSV")
    export.add_argument("file")

    imp = sub.add_parser("import", help="Import transactions from CSV")
    imp.add_argument("file")

    args = parser.parse_args()
    logging.basicConfig(filename="expense_manager.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    service = build_service(args.db)

    try:
        if args.command == "add":
            transaction_id = service.add_transaction(
                TransactionType(args.type), args.amount, args.category,
                args.note, date.fromisoformat(args.date)
            )
            logging.info("Added transaction id=%s", transaction_id)
            print(f"Transaction added successfully. ID: {transaction_id}")

        elif args.command == "list":
            entries = service.transactions.list_all()
            if not entries:
                print("No transactions found.")
            for item in entries:
                print(f"#{item.id:<4} {item.transaction_date} | {item.kind.value:<7} | "
                      f"{print_money(item.amount):>12} | {item.category} | {item.note}")

        elif args.command == "summary":
            result = service.monthly_summary(args.year, args.month)
            print(f"\nSummary for {args.year}-{args.month:02d}")
            print(f"Income:   {print_money(result['income'])}")
            print(f"Expenses: {print_money(result['expenses'])}")
            print(f"Balance:  {print_money(result['balance'])}")
            print(f"Transactions: {result['count']}")
            print("\nExpenses by category:")
            for category, amount in result["by_category"].items():
                print(f"  {category:<20} {print_money(amount)}")

        elif args.command == "budget":
            limit = service.parse_amount(args.limit)
            service.budgets.set_budget(args.category, limit)
            print(f"Monthly budget saved for {args.category}: {print_money(limit)}")

        elif args.command == "budget-status":
            rows = service.budget_status(args.year, args.month)
            if not rows:
                print("No budgets have been configured.")
            for category, spent, limit, remaining in rows:
                state = "OVER BUDGET" if remaining < 0 else "Within budget"
                print(f"{category:<20} spent {print_money(spent):>10} / "
                      f"{print_money(limit):>10} | remaining {print_money(remaining):>10} | {state}")

        elif args.command == "delete":
            deleted = service.transactions.delete(args.id)
            print("Transaction deleted." if deleted else "Transaction ID not found.")

        elif args.command == "export":
            count = service.export_csv(args.file)
            print(f"Exported {count} transactions to {args.file}")

        elif args.command == "import":
            count = service.import_csv(args.file)
            print(f"Imported {count} transactions from {args.file}")

    except (ValueError, OSError) as error:
        logging.exception("Command failed")
        parser.error(str(error))


if __name__ == "__main__":
    run()
