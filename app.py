"""Streamlit UI for the Student Expense Tracker.

Run locally with:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import streamlit as st

import expenses as ex

st.set_page_config(page_title="Student Expense Tracker", page_icon="💰", layout="wide")
st.title("💰 Student Expense Tracker")
st.caption("Log what you spend, see where the money goes, and stay within your budget.")

conn = ex.connect()

# ---- Sidebar: add an expense -------------------------------------------------
with st.sidebar:
    st.header("Add an expense")
    with st.form("add_form", clear_on_submit=True):
        spent_on = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", ex.CATEGORIES)
        amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        note = st.text_input("Note (optional)", max_chars=100)
        submitted = st.form_submit_button("Save expense")

    if submitted:
        try:
            ex.add_expense(conn, spent_on, category, amount, note)
            st.success("Expense saved")
        except ValueError as err:
            st.error(str(err))

    st.header("Monthly budget")
    budget = st.number_input("Budget (₹)", min_value=1.0, value=5000.0, step=100.0)

# ---- Main area ---------------------------------------------------------------
all_expenses = ex.list_expenses(conn)

if not all_expenses:
    st.info("No expenses yet. Add your first one from the sidebar.")
    st.stop()

df = pd.DataFrame(all_expenses)
this_month = date.today().strftime("%Y-%m")
month_total = sum(e["amount"] for e in all_expenses if e["spent_on"].startswith(this_month))
percent, status = ex.budget_status(month_total, budget)

col1, col2, col3 = st.columns(3)
col1.metric("Spent this month", f"₹{month_total:,.0f}")
col2.metric("Budget used", f"{percent}%")
col3.metric("Status", status)
st.progress(min(percent, 100) / 100)

left, right = st.columns(2)
with left:
    st.subheader("Spending by category")
    by_cat = pd.Series(ex.total_by_category(all_expenses), name="Amount")
    st.bar_chart(by_cat)
with right:
    st.subheader("Spending by month")
    by_month = pd.Series(ex.total_by_month(all_expenses), name="Amount")
    st.bar_chart(by_month)

st.subheader("All expenses")
st.dataframe(
    df[["id", "spent_on", "category", "amount", "note"]],
    hide_index=True,
    width="stretch",
)

with st.expander("Delete an expense"):
    expense_id = st.number_input("Expense ID to delete", min_value=1, step=1)
    if st.button("Delete"):
        ex.delete_expense(conn, int(expense_id))
        st.rerun()
