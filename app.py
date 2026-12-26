"""Streamlit UI for the Student Expense Tracker.

Run locally with:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import streamlit as st

import expenses as ex

st.set_page_config(page_title="Student Expense Tracker", page_icon="💰", layout="wide")

# ---- Styling: animated gradient background, glass cards, glowing buttons ----
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, .stApp, [class*="st-"] { font-family: 'Inter', system-ui, sans-serif; }

.stApp {
    background:
        radial-gradient(900px circle at 10% -10%, rgba(99,102,241,0.18), transparent 60%),
        radial-gradient(700px circle at 100% 0%, rgba(45,212,191,0.10), transparent 55%),
        linear-gradient(180deg, #0b1020 0%, #0f172a 100%);
    background-attachment: fixed;
}

.block-container { animation: fadeUp 0.6s ease-out both; }
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

h1 { color: #f8fafc !important; font-weight: 700 !important; letter-spacing: -0.02em; }
h2, h3 { color: #e2e8f0 !important; font-weight: 600 !important; letter-spacing: -0.01em; }
p, label, [data-testid="stMarkdownContainer"], .stCaption { color: #cbd5e1; }

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-top: 2px solid #818cf8;
    border-radius: 14px;
    padding: 18px 20px;
    transition: transform 0.2s ease, background 0.2s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    background: rgba(255,255,255,0.07);
}
[data-testid="stMetricLabel"] { color: #94a3b8 !important; }
[data-testid="stMetricValue"] { color: #f8fafc !important; }

[data-testid="stSidebar"] {
    background: #0b1224 !important;
    border-right: 1px solid rgba(255,255,255,0.06);
}

.stButton > button, [data-testid="stFormSubmitButton"] button {
    background: #6366f1;
    color: #ffffff;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    font-weight: 600;
    padding: 0.55rem 1.1rem;
    transition: background 0.2s ease, transform 0.15s ease;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    background: #4f46e5;
    transform: translateY(-1px);
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.08);
    overflow: hidden;
}
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
}
.stProgress > div > div > div > div { background: #2dd4bf !important; }
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)

st.title("Student Expense Tracker")
st.caption("Record expenses, review spending by category and month, and track your monthly budget.")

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
            st.success("Expense saved.")
        except ValueError as err:
            st.error(str(err))

    st.header("Monthly budget")
    budget = st.number_input("Budget (₹)", min_value=1.0, value=5000.0, step=100.0)

# ---- Main area ---------------------------------------------------------------
all_expenses = ex.list_expenses(conn)

if not all_expenses:
    st.info("No expenses recorded yet. Add your first expense from the sidebar.")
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
