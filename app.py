"""Streamlit UI for the Student Expense Tracker.

Run locally with:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import expenses as ex

st.set_page_config(page_title="Student Expense Tracker", page_icon="💰", layout="wide")

# ---- Styling: animated gradient background, glass cards, glowing buttons ----
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, .stApp, [class*="st-"] { font-family: 'Inter', system-ui, sans-serif; }

.stApp {
    background: #000000 !important;
}

.block-container { animation: fadeUp 0.6s ease-out both; }
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

h1 {
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #f8fafc 0%, #a5b4fc 40%, #f8fafc 60%, #5eead4 100%);
    background-size: 250% auto;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 6s linear infinite;
}
@keyframes shimmer { to { background-position: 250% center; } }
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
    transform: translateY(-3px);
    background: rgba(255,255,255,0.07);
    box-shadow: 0 10px 30px rgba(129,140,248,0.25);
}
[data-testid="stMetricLabel"] { color: #94a3b8 !important; }
[data-testid="stMetricValue"] { color: #f8fafc !important; }

[data-testid="stSidebar"] {
    background: #050505 !important;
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

# ---- Background: small animals drifting across a black screen ----------------
ANIMAL_CSS = """
<style>
.bg-animals {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}
.bg-animals .animal {
    position: absolute;
    font-size: var(--s);
    opacity: 0.6;
    animation: roam var(--d) linear var(--dl) infinite;
    filter: drop-shadow(0 0 6px rgba(255,255,255,0.25));
}
@keyframes roam {
    0%   { transform: translate(-10vw, 0) rotate(-4deg); }
    25%  { transform: translate(25vw, -14px) rotate(4deg); }
    50%  { transform: translate(60vw, 10px) rotate(-4deg); }
    75%  { transform: translate(90vw, -10px) rotate(4deg); }
    100% { transform: translate(115vw, 0) rotate(-4deg); }
}
.block-container, [data-testid="stSidebar"] { position: relative; z-index: 1; }
</style>
"""

ANIMALS = [
    ("🐶", 8, 26, 46, -6), ("🐱", 20, 34, 52, -30), ("🐰", 33, 22, 40, -18),
    ("🦊", 46, 30, 58, -40), ("🐼", 58, 26, 44, -12), ("🐢", 70, 24, 62, -50),
    ("🐠", 82, 28, 50, -22), ("🦋", 14, 40, 36, -8), ("🐸", 40, 44, 48, -34),
    ("🐥", 65, 38, 42, -16), ("🐨", 90, 42, 56, -44), ("🐝", 28, 14, 30, -2),
]
animal_spans = "".join(
    f'<span class="animal" style="top:{top}%; --s:{size}px; --d:{dur}s; --dl:{delay}s">{emoji}</span>'
    for emoji, top, size, dur, delay in ANIMALS
)
ANIMAL_LAYER = f'<div class="bg-animals">{animal_spans}</div>'
st.markdown(ANIMAL_CSS, unsafe_allow_html=True)
st.markdown(ANIMAL_LAYER, unsafe_allow_html=True)

st.title("Student Expense Tracker")
st.caption("Record expenses, review spending by category and month, and track your monthly budget.")

conn = ex.connect()

# ---- Celebration: sparkle and fireworks burst after an expense is saved ------
FIREWORKS = """
<div id="wrap" style="position:relative;height:300px;overflow:hidden;background:transparent;"></div>
<script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.3/dist/confetti.browser.min.js"></script>
<script>
const wrap = document.getElementById("wrap");
const canvas = document.createElement("canvas");
canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;";
wrap.appendChild(canvas);
const fire = confetti.create(canvas, { resize: true, useWorker: false });
const colors = ["#818cf8", "#2dd4bf", "#f9a8d4", "#fde68a", "#ffffff"];

// Gold sparkle burst from the centre
fire({ particleCount: 90, spread: 80, startVelocity: 35, origin: { x: 0.5, y: 0.9 }, colors, scalar: 0.9 });

// Three fireworks bursts at random points
let bursts = 0;
const timer = setInterval(() => {
  fire({
    particleCount: 60,
    spread: 360,
    startVelocity: 25,
    ticks: 120,
    origin: { x: 0.15 + Math.random() * 0.7, y: 0.2 + Math.random() * 0.4 },
    colors,
    scalar: 0.8,
  });
  if (++bursts >= 3) clearInterval(timer);
}, 450);
</script>
"""

# ---- Sidebar: add an expense -------------------------------------------------
with st.sidebar:
    st.header("Add an expense")
    with st.form("add_form", clear_on_submit=True):
        spent_on = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", ex.CATEGORIES)
        amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        note = st.text_input("Note (optional)", max_chars=100)
        submitted = st.form_submit_button("Save expense")

    just_saved = False
    if submitted:
        try:
            ex.add_expense(conn, spent_on, category, amount, note)
            just_saved = True
            st.success("Expense saved.")
        except ValueError as err:
            st.error(str(err))

    st.header("Monthly budget")
    budget = st.number_input("Budget (₹)", min_value=1.0, value=5000.0, step=100.0)

# ---- Main area ---------------------------------------------------------------
if just_saved:
    components.html(FIREWORKS, height=300)
all_expenses = ex.list_expenses(conn)

if not all_expenses:
    st.info("No expenses recorded yet. Add your first expense from the sidebar.")
    st.stop()

df = pd.DataFrame(all_expenses)
df.insert(0, "No.", range(1, len(df) + 1))  # always 1, 2, 3... (newest first)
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
    df[["No.", "spent_on", "category", "amount", "note"]],
    hide_index=True,
    width="stretch",
)

with st.expander("Delete an expense"):
    # Map each readable label to its database id, so you choose from a list
    # instead of typing an ID.
    labels = {}
    for no, e in enumerate(all_expenses, start=1):
        text = f"{no}. {e['spent_on']} | {e['category']} | ₹{e['amount']:,.0f}"
        if e["note"]:
            text += f" | {e['note']}"
        labels[text] = e["id"]
    choice = st.selectbox("Choose the expense to delete", list(labels.keys()))
    if st.button("Delete selected expense"):
        ex.delete_expense(conn, labels[choice])
        st.rerun()
