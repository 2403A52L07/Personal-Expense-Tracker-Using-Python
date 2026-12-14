"""Unit tests for the Personal Expense Tracker."""

import tempfile
import unittest
from pathlib import Path

from expense_tracker.database import (
    add_expense,
    category_summary,
    delete_expense,
    initialize_database,
    list_expenses,
)
from expense_tracker.validation import amount_to_paise, validate_date, validate_month


class ValidationTests(unittest.TestCase):
    def test_amount_conversion(self):
        self.assertEqual(amount_to_paise("125.50"), 12550)

    def test_amount_rejects_more_than_two_decimal_places(self):
        with self.assertRaises(ValueError):
            amount_to_paise("12.345")

    def test_amount_rejects_zero(self):
        with self.assertRaises(ValueError):
            amount_to_paise("0")

    def test_date_validation(self):
        self.assertEqual(validate_date("2026-12-14"), "2026-12-14")

    def test_month_validation(self):
        self.assertEqual(validate_month("2026-12"), "2026-12")


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"
        initialize_database(self.database_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_list_expense(self):
        expense_id = add_expense(self.database_path, 25000, "Food", "Lunch", "2026-12-14")
        expenses = list_expenses(self.database_path)
        self.assertEqual(expenses[0]["id"], expense_id)
        self.assertEqual(expenses[0]["amount_paise"], 25000)
        self.assertEqual(expenses[0]["category"], "Food")

    def test_category_summary(self):
        add_expense(self.database_path, 10000, "Travel", "Bus", "2026-12-01")
        add_expense(self.database_path, 5000, "Travel", "Auto", "2026-12-02")
        summary = category_summary(self.database_path)
        self.assertEqual(summary[0]["category"], "Travel")
        self.assertEqual(summary[0]["total_paise"], 15000)
        self.assertEqual(summary[0]["item_count"], 2)

    def test_delete_expense(self):
        expense_id = add_expense(self.database_path, 10000, "Food", "Meal", "2026-12-01")
        self.assertTrue(delete_expense(self.database_path, expense_id))
        self.assertEqual(list_expenses(self.database_path), [])
        self.assertFalse(delete_expense(self.database_path, expense_id))

    def test_month_filter(self):
        add_expense(self.database_path, 10000, "Food", "One", "2026-11-30")
        add_expense(self.database_path, 20000, "Food", "Two", "2026-12-01")
        self.assertEqual(len(list_expenses(self.database_path, "2026-12")), 1)


if __name__ == "__main__":
    unittest.main()
