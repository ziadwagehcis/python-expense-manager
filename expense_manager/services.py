import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from .models import Transaction, TransactionType
from .repository import TransactionRepository, BudgetRepository


class ExpenseService:
    def __init__(self, transactions: TransactionRepository,
                 budgets: BudgetRepository) -> None:
        self.transactions = transactions
        self.budgets = budgets

    @staticmethod
    def parse_amount(value: str) -> Decimal:
        try:
            amount = Decimal(value.strip())
        except (InvalidOperation, AttributeError):
            raise ValueError("Enter a valid numeric amount, for example 125.50.")
        if not amount.is_finite() or amount <= 0:
            raise ValueError("Amount must be a positive number.")
        return amount.quantize(Decimal("0.01"))

    def add_transaction(self, kind: TransactionType, amount: str,
                        category: str, note: str = "",
                        transaction_date: date | None = None) -> int:
        if not category.strip():
            raise ValueError("Category cannot be empty.")
        transaction = Transaction(
            id=None,
            kind=kind,
            amount=self.parse_amount(amount),
            category=category.strip(),
            note=note.strip(),
            transaction_date=transaction_date or date.today()
        )
        return self.transactions.add(transaction)

    def monthly_summary(self, year: int, month: int) -> dict:
        entries = self.transactions.by_month(year, month)
        income = sum((t.amount for t in entries if t.kind == TransactionType.INCOME), Decimal("0"))
        expenses = sum((t.amount for t in entries if t.kind == TransactionType.EXPENSE), Decimal("0"))
        categories: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        for item in entries:
            if item.kind == TransactionType.EXPENSE:
                categories[item.category] += item.amount
        return {
            "income": income,
            "expenses": expenses,
            "balance": income - expenses,
            "by_category": dict(sorted(categories.items(), key=lambda pair: pair[1], reverse=True)),
            "count": len(entries),
        }

    def budget_status(self, year: int, month: int) -> list[tuple[str, Decimal, Decimal, Decimal]]:
        summary = self.monthly_summary(year, month)
        budgets = self.budgets.all_budgets()
        result = []
        for category, limit in budgets.items():
            spent = summary["by_category"].get(category, Decimal("0"))
            result.append((category, spent, limit, limit - spent))
        return sorted(result, key=lambda item: item[0].lower())

    def export_csv(self, destination: str) -> int:
        entries = self.transactions.list_all()
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "type", "amount", "category", "note", "date"])
            for t in entries:
                writer.writerow([t.id, t.kind.value, str(t.amount), t.category,
                                 t.note, t.transaction_date.isoformat()])
        return len(entries)

    def import_csv(self, source: str) -> int:
        imported = 0
        with Path(source).open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            required = {"type", "amount", "category", "note", "date"}
            if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
                raise ValueError("CSV must contain: type, amount, category, note, date.")
            for row in reader:
                kind = TransactionType(row["type"].strip().lower())
                parsed_date = date.fromisoformat(row["date"].strip())
                self.add_transaction(kind, row["amount"], row["category"],
                                      row.get("note", ""), parsed_date)
                imported += 1
        return imported
