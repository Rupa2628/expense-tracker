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
.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(79,172,254,0.35), transparent 40%),
        radial-gradient(circle at 85% 10%, rgba(240,147,251,0.35), transparent 40%),
        radial-gradient(circle at 50% 100%, rgba(0,242,96,0.20), transparent 45%),
        linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    background-attachment: fixed;
}
h1 {
    background: linear-gradient(90deg, #f9d423, #ff4e50, #f9d423);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shine 4s linear infinite;
    font-weight: 800 !important;
}
@keyframes shine { to { background-position: 200% center; } }
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 18px;
    padding: 18px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.35);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 40px rgba(240,147,251,0.35);
}
[data-testid="stSidebar"] {
    background: rgba(15,12,41,0.85) !important;
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,255,255,0.1);
}
.stButton > button, [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg, #f953c6, #b91d73);
    color: white;
    border: none;
    border-radius: 14px;
    font-weight: 700;
    padding: 0.6rem 1.2rem;
    box-shadow: 0 6px 18px rgba(249,83,198,0.45);
    transition: transform 0.2s ease;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    transform: scale(1.04);
}
[data-testid="stDataFrame"] { border-radius: 16px; overflow: hidden; }
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #00f260, #0575e6) !important;
}
h2, h3 { color: #ffffff !important; }
p, label, .stCaption, [data-testid="stMarkdownContainer"] { color: #e8e8f5; }
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)

st.title("💰 Student Expense Tracker")
st.caption("Log what you spend, see where the money goes, and stay within your budget ✨")

conn = ex.connect()

# ---- Sidebar: add an expense -------------------------------------------------
with st.sidebar:
    st.header("➕ Add an expense")
    with st.form("add_form", clear_on_submit=True):
        spent_on = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", ex.CATEGORIES)
        amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        note = st.text_input("Note (optional)", max_chars=100)
        submitted = st.form_submit_button("Save expense")

    if submitted:
        try:
            ex.add_expense(conn, spent_on, category, amount, note)
            st.success("Expense saved 🎉")
            st.balloons()
        except ValueError as err:
            st.error(str(err))

    st.header("🎯 Monthly budget")
    budget = st.number_input("Budget (₹)", min_value=1.0, value=5000.0, step=100.0)

# ---- Main area ---------------------------------------------------------------
all_expenses = ex.list_expenses(conn)

if not all_expenses:
    st.info("No expenses yet. Add your first one from the sidebar 🚀")
    st.stop()

df = pd.DataFrame(all_expenses)
this_month = date.today().strftime("%Y-%m")
month_total = sum(e["amount"] for e in all_expenses if e["spent_on"].startswith(this_month))
percent, status = ex.budget_status(month_total, budget)

status_icon = {"On track": "🟢", "Close to your limit": "🟡", "Over budget": "🔴"}.get(status, "")

col1, col2, col3 = st.columns(3)
col1.metric("💸 Spent this month", f"₹{month_total:,.0f}")
col2.metric("📊 Budget used", f"{percent}%")
col3.metric("🏁 Status", f"{status_icon} {status}")
st.progress(min(percent, 100) / 100)

left, right = st.columns(2)
with left:
    st.subheader("🍕 Spending by category")
    by_cat = pd.Series(ex.total_by_category(all_expenses), name="Amount")
    st.bar_chart(by_cat)
with right:
    st.subheader("📅 Spending by month")
    by_month = pd.Series(ex.total_by_month(all_expenses), name="Amount")
    st.bar_chart(by_month)

st.subheader("🧾 All expenses")
st.dataframe(
    df[["id", "spent_on", "category", "amount", "note"]],
    hide_index=True,
    width="stretch",
)

with st.expander("🗑️ Delete an expense"):
    expense_id = st.number_input("Expense ID to delete", min_value=1, step=1)
    if st.button("Delete"):
        ex.delete_expense(conn, int(expense_id))
        st.rerun()
