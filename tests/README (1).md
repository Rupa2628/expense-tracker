# 💰 Student Expense Tracker

A small web app to log daily expenses, see where the money goes, and track a monthly budget.
Built with Python, Streamlit, SQLite and pandas.

## Features
- Add, view and delete expenses (date, category, amount, note)
- Spending totals by category and by month, with bar charts
- Monthly budget tracker showing % used and status (On track / Close to your limit / Over budget)
- Input validation (no zero or negative amounts, only known categories)
- Unit tests for the core logic

## Project structure
```
expense-tracker/
├── app.py              # Streamlit UI (forms, charts, tables)
├── expenses.py         # Core logic: database, totals, budget status
├── tests/
│   └── test_expenses.py # Unit tests (pytest)
├── requirements.txt
├── .gitignore
└── README.md
```

## How it works
1. **Storage:** `expenses.py` creates a SQLite table `expenses` (id, spent_on, category, amount, note) the first time the app runs.
2. **Validation:** `add_expense()` rejects unknown categories, amounts ≤ 0, and non-date values before inserting.
3. **Aggregation:** `total_by_category()` and `total_by_month()` loop over the rows and add up amounts in a dictionary.
4. **Budget:** `budget_status()` divides spending by the budget and returns the percentage and a status message.
5. **UI:** `app.py` builds the page. Streamlit reruns the script on every interaction, so the totals and charts always reflect the database.

## Run it locally
```bash
git clone https://github.com/Rupa2628/expense-tracker.git
cd expense-tracker
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q              # run the tests
streamlit run app.py             # open http://localhost:8501
```

## Live demo
Deployed on Streamlit Community Cloud: `https://expense-tracker-qypqjorjnkuune4aquebs4.streamlit.app`

## Future improvements
- Edit existing expenses
- Export to CSV
- Per-category budgets
- User login with a hosted database

## Author
Rupa Srivalli Modugu — B.Tech (ECE), Sai Spurthi Institute of Technology
