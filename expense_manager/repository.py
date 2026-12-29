from datetime import date
from decimal import Decimal
from typing import Iterable
from .database import Database
from .models import Transaction, TransactionType


class TransactionRepository:
    def __init__(self, database: Database) -> None:
        self.database = database

    def add(self, transaction: Transaction) -> int:
        with self.database.connect() as conn:
            cursor = conn.execute(
                """INSERT INTO transactions
                   (kind, amount, category, note, transaction_date)
                   VALUES (?, ?, ?, ?, ?)""",
                (transaction.kind.value, str(transaction.amount),
                 transaction.category.strip(), transaction.note.strip(),
                 transaction.transaction_date.isoformat())
            )
            return int(cursor.lastrowid)

    def list_all(self) -> list[Transaction]:
        with self.database.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM transactions ORDER BY transaction_date DESC, id DESC"
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def delete(self, transaction_id: int) -> bool:
        with self.database.connect() as conn:
            cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
            return cursor.rowcount > 0

    def by_month(self, year: int, month: int) -> list[Transaction]:
        prefix = f"{year:04d}-{month:02d}-"
        with self.database.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM transactions WHERE transaction_date LIKE ? ORDER BY transaction_date",
                (prefix + "%",)
            ).fetchall()
        return [self._from_row(row) for row in rows]

    @staticmethod
    def _from_row(row) -> Transaction:
        return Transaction(
            id=row["id"],
            kind=TransactionType(row["kind"]),
            amount=Decimal(row["amount"]),
            category=row["category"],
            note=row["note"],
            transaction_date=date.fromisoformat(row["transaction_date"])
        )


class BudgetRepository:
    def __init__(self, database: Database) -> None:
        self.database = database

    def set_budget(self, category: str, limit: Decimal) -> None:
        with self.database.connect() as conn:
            conn.execute("""
                INSERT INTO budgets(category, monthly_limit) VALUES (?, ?)
                ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit
            """, (category.strip(), str(limit)))

    def all_budgets(self) -> dict[str, Decimal]:
        with self.database.connect() as conn:
            rows = conn.execute("SELECT category, monthly_limit FROM budgets").fetchall()
        return {row["category"]: Decimal(row["monthly_limit"]) for row in rows}
