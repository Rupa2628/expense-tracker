"""Core logic for the Student Expense Tracker.

Kept separate from the Streamlit UI so it can be tested without a browser.
Data is stored in a local SQLite database.
"""
import sqlite3
from datetime import date

CATEGORIES = ["Food", "Travel", "Books", "Study Material", "Entertainment", "Bills", "Other"]


def connect(db_path="expenses.db"):
    """Open (and create if needed) the database and return a connection."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            spent_on TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            note TEXT
        )
        """
    )
    conn.commit()
    return conn


def add_expense(conn, spent_on, category, amount, note=""):
    """Validate and insert one expense. Raises ValueError on bad input."""
    if category not in CATEGORIES:
        raise ValueError(f"Unknown category: {category}")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    if not isinstance(spent_on, date):
        raise ValueError("Date must be a datetime.date")
    conn.execute(
        "INSERT INTO expenses (spent_on, category, amount, note) VALUES (?, ?, ?, ?)",
        (spent_on.isoformat(), category, float(amount), note.strip()),
    )
    conn.commit()


def list_expenses(conn):
    """Return all expenses, newest first, as a list of dicts."""
    rows = conn.execute(
        "SELECT id, spent_on, category, amount, note FROM expenses ORDER BY spent_on DESC, id DESC"
    ).fetchall()
    return [dict(r) for r in rows]


def delete_expense(conn, expense_id):
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()


def total_by_category(expenses):
    """Sum amounts per category: {'Food': 350.0, ...}."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0.0) + e["amount"]
    return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))


def total_by_month(expenses):
    """Sum amounts per 'YYYY-MM': {'2026-12': 900.0, ...}, oldest month first."""
    totals = {}
    for e in expenses:
        month = e["spent_on"][:7]
        totals[month] = totals.get(month, 0.0) + e["amount"]
    return dict(sorted(totals.items()))


def budget_status(total_spent, monthly_budget):
    """Return (percent_used, message) for a monthly budget."""
    if monthly_budget <= 0:
        raise ValueError("Budget must be greater than zero")
    percent = round(total_spent / monthly_budget * 100, 1)
    if percent >= 100:
        message = "Over budget"
    elif percent >= 80:
        message = "Close to your limit"
    else:
        message = "On track"
    return percent, message
