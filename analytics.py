import numpy as np
import pandas as pd

EXPENSE_TYPES = ["Expense", "Credit Card Purchase"]
INCOME_TYPES = ["Income"]

def prepare_transactions(df):
    if df.empty:
        return df.copy()
    out = df.copy()
    out["transaction_date"] = pd.to_datetime(out["transaction_date"], errors="coerce")
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce").fillna(0.0)
    out["month"] = out["transaction_date"].dt.to_period("M").astype(str)
    out["day"] = out["transaction_date"].dt.date
    return out

def financial_summary(df):
    d = prepare_transactions(df)
    if d.empty:
        return {"income":0.0,"expenses":0.0,"balance":0.0,"savings":0.0,"savings_rate":0.0}
    income = float(d.loc[d.transaction_type.isin(INCOME_TYPES), "amount"].sum())
    expenses = float(d.loc[d.transaction_type.isin(EXPENSE_TYPES), "amount"].sum())
    savings = income - expenses
    return {"income":income,"expenses":expenses,"balance":savings,
            "savings":savings,"savings_rate":(savings/income*100 if income else 0.0)}

def monthly_frame(df):
    d = prepare_transactions(df)
    if d.empty:
        return pd.DataFrame(columns=["month","Income","Expenses","Savings"])
    income = d[d.transaction_type.isin(INCOME_TYPES)].groupby("month").amount.sum()
    expenses = d[d.transaction_type.isin(EXPENSE_TYPES)].groupby("month").amount.sum()
    idx = sorted(set(income.index).union(expenses.index))
    out = pd.DataFrame({"month":idx})
    out["Income"] = out.month.map(income).fillna(0).astype(float)
    out["Expenses"] = out.month.map(expenses).fillna(0).astype(float)
    out["Savings"] = out["Income"] - out["Expenses"]
    return out

def build_insights(df):
    d = prepare_transactions(df)
    if d.empty:
        return ["Add your first transaction to unlock personalized insights."]
    insights = []
    expenses = d[d.transaction_type.isin(EXPENSE_TYPES)]
    if not expenses.empty:
        by_cat = expenses.groupby("category").amount.sum().sort_values(ascending=False)
        insights.append(f"{by_cat.index[0]} is your highest spending category (₹{by_cat.iloc[0]:,.0f}).")
        daily = expenses.groupby("day").amount.sum()
        insights.append(f"Your average spending per active transaction day is ₹{daily.mean():,.0f}.")
        monthly_exp = expenses.groupby("month").amount.sum().sort_index()
        if len(monthly_exp) >= 2:
            prev, curr = monthly_exp.iloc[-2], monthly_exp.iloc[-1]
            if prev > 0:
                change = (curr-prev)/prev*100
                direction = "more" if change >= 0 else "less"
                insights.append(f"Expenses are {abs(change):.1f}% {direction} in {monthly_exp.index[-1]} than the previous month.")
    m = monthly_frame(d)
    if len(m) >= 2:
        prev, curr = m.iloc[-2], m.iloc[-1]
        if prev["Income"] > 0:
            growth = (curr["Income"]-prev["Income"])/prev["Income"]*100
            insights.append(f"Monthly income changed by {growth:+.1f}% compared with the previous month.")
    s = financial_summary(d)
    insights.append(f"Your overall savings rate is {s['savings_rate']:.1f}%.")
    return insights

def budget_status(transactions, budgets, month):
    d = prepare_transactions(transactions)
    if d.empty or budgets.empty:
        return pd.DataFrame(columns=["category","budget","spent","utilization_pct","status"])
    month_exp = d[(d.month == month) & d.transaction_type.isin(EXPENSE_TYPES)]
    spent = month_exp.groupby("category").amount.sum()
    b = budgets[budgets.month == month].copy()
    if b.empty:
        return pd.DataFrame(columns=["category","budget","spent","utilization_pct","status"])
    b["spent"] = b.category.map(spent).fillna(0.0)
    b["utilization_pct"] = np.where(b.amount > 0, b.spent/b.amount*100, 0)
    b["status"] = np.where(b.utilization_pct > 100, "Over budget",
                    np.where(b.utilization_pct >= 80, "Near limit", "On track"))
    return b.rename(columns={"amount":"budget"})[["category","budget","spent","utilization_pct","status"]]


def friend_expense_summary(df):
    """Return expenses tagged to friends, grouped by friend name."""
    d = prepare_transactions(df)
    if d.empty or "friend_name" not in d.columns:
        return pd.DataFrame(columns=["friend_name", "total_expenses", "transactions"])
    d = d[d.transaction_type.isin(EXPENSE_TYPES)].copy()
    d["friend_name"] = d["friend_name"].fillna("").astype(str).str.strip()
    d = d[d.friend_name != ""]
    if d.empty:
        return pd.DataFrame(columns=["friend_name", "total_expenses", "transactions"])
    return (d.groupby("friend_name", as_index=False)
              .agg(total_expenses=("amount", "sum"), transactions=("id", "count"))
              .sort_values("total_expenses", ascending=False))
