import tempfile
import unittest
from datetime import date
from pathlib import Path
from decimal import Decimal

from expense_manager.database import Database
from expense_manager.models import TransactionType
from expense_manager.repository import TransactionRepository, BudgetRepository
from expense_manager.services import ExpenseService


class ExpenseServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db = Database(str(Path(self.temp_dir.name) / "test.db"))
        self.service = ExpenseService(TransactionRepository(db), BudgetRepository(db))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_monthly_summary(self):
        self.service.add_transaction(TransactionType.INCOME, "10000", "Salary",
                                     transaction_date=date(2026, 12, 1))
        self.service.add_transaction(TransactionType.EXPENSE, "125.50", "Food",
                                     transaction_date=date(2026, 12, 2))
        result = self.service.monthly_summary(2026, 12)
        self.assertEqual(result["income"], Decimal("10000"))
        self.assertEqual(result["expenses"], Decimal("125.50"))
        self.assertEqual(result["balance"], Decimal("9874.50"))

    def test_rejects_invalid_amount(self):
        with self.assertRaises(ValueError):
            self.service.parse_amount("-10")

    def test_budget_status(self):
        self.service.add_transaction(TransactionType.EXPENSE, "250", "Transport",
                                     transaction_date=date(2026, 12, 3))
        self.service.budgets.set_budget("Transport", Decimal("200"))
        status = self.service.budget_status(2026, 12)
        self.assertEqual(status[0][3], Decimal("-50"))


if __name__ == "__main__":
    unittest.main()
