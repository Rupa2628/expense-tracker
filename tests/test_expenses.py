import sqlite3
from datetime import date

import pytest

import expenses as ex


@pytest.fixture
def conn():
    # In-memory database so every test starts empty.
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute(
        """CREATE TABLE expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT, spent_on TEXT NOT NULL,
            category TEXT NOT NULL, amount REAL NOT NULL CHECK (amount > 0), note TEXT)"""
    )
    return c


def test_add_and_list(conn):
    ex.add_expense(conn, date(2026, 12, 1), "Food", 120, " lunch ")
    rows = ex.list_expenses(conn)
    assert len(rows) == 1
    assert rows[0]["category"] == "Food"
    assert rows[0]["amount"] == 120.0
    assert rows[0]["note"] == "lunch"


def test_rejects_zero_or_negative_amount(conn):
    with pytest.raises(ValueError):
        ex.add_expense(conn, date(2026, 12, 1), "Food", 0)
    with pytest.raises(ValueError):
        ex.add_expense(conn, date(2026, 12, 1), "Food", -5)


def test_rejects_unknown_category(conn):
    with pytest.raises(ValueError):
        ex.add_expense(conn, date(2026, 12, 1), "Gaming", 100)


def test_rejects_non_date(conn):
    with pytest.raises(ValueError):
        ex.add_expense(conn, "2026-12-01", "Food", 100)


def test_delete(conn):
    ex.add_expense(conn, date(2026, 12, 1), "Food", 50)
    expense_id = ex.list_expenses(conn)[0]["id"]
    ex.delete_expense(conn, expense_id)
    assert ex.list_expenses(conn) == []


def test_total_by_category_sorted_largest_first():
    data = [
        {"category": "Food", "amount": 100, "spent_on": "2026-12-01"},
        {"category": "Travel", "amount": 300, "spent_on": "2026-12-02"},
        {"category": "Food", "amount": 50, "spent_on": "2026-12-03"},
    ]
    assert ex.total_by_category(data) == {"Travel": 300, "Food": 150}


def test_total_by_month_oldest_first():
    data = [
        {"category": "Food", "amount": 100, "spent_on": "2026-12-01"},
        {"category": "Food", "amount": 40, "spent_on": "2026-11-20"},
        {"category": "Food", "amount": 60, "spent_on": "2026-12-15"},
    ]
    assert ex.total_by_month(data) == {"2026-11": 40, "2026-12": 160}


@pytest.mark.parametrize(
    "spent, budget, expected",
    [(500, 1000, (50.0, "On track")), (850, 1000, (85.0, "Close to your limit")), (1200, 1000, (120.0, "Over budget"))],
)
def test_budget_status(spent, budget, expected):
    assert ex.budget_status(spent, budget) == expected


def test_budget_must_be_positive():
    with pytest.raises(ValueError):
        ex.budget_status(100, 0)
