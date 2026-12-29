from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


@dataclass(frozen=True)
class Transaction:
    id: int | None
    kind: TransactionType
    amount: Decimal
    category: str
    note: str
    transaction_date: date

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if not self.category.strip():
            raise ValueError("Category cannot be empty.")
