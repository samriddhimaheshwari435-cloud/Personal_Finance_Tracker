import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date

from db import (
    init_db, query_df, execute, add_transaction, update_transaction,
    delete_transaction, transaction_frame, get_cards, get_borrowings,
    liability_summary, add_card, add_borrowing, save_budget,
    save_goal, update_goal
)

from analytics import (
    financial_summary, monthly_frame, build_insights,
    budget_status, prepare_transactions
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💸",
    layout="wide"
)

init_db()


# --------------------------------------------------
# CUSTOM CSS - SOFT PASTEL THEME
# --------------------------------------------------
# --------------------------------------------------
# CUSTOM CSS - DARK THEME
# --------------------------------------------------

# --------------------------------------------------
# CUSTOM CSS - DARK FINANCE THEME
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --background: #0B1220;
    --card: #151F30;
    --input: #1C293B;
    --text: #E8EEF7;
    --heading: #F4F7FC;
    --muted: #B5C1D1;
    --border: #34445B;
    --accent: #23866F;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp,
[data-testid="stMain"] {
    background: var(--background);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: var(--background);
}

[data-testid="stSidebar"] {
    background: #111B2B;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: var(--text) !important;
}

[data-testid="stSidebar"] [aria-checked="true"] {
    background: #263C50 !important;
    border-radius: 8px;
}

h1, h2, h3, h4, h5 {
    color: var(--heading) !important;
    font-weight: 700 !important;
}

p, label, li {
    color: var(--text);
}

[data-testid="stCaptionContainer"] p {
    color: var(--muted) !important;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: #101A2B !important;
    padding: 22px 22px !important;
    min-height: 130px !important;
    border: 1px solid #2B3A52 !important;
    border-radius: 16px !important;
    overflow: visible !important;
    width: 100% !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #AEBBCD !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

/* Value: never truncate (no "..."), scale with screen width */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #FFFFFF !important;
    font-size: clamp(22px, 2.2vw, 34px) !important;
    font-weight: 800 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    word-break: keep-all !important;
    overflow: visible !important;
    text-overflow: clip !important;
    max-width: none !important;
}

/* FORMS */

div[data-testid="stForm"] {
    background: var(--card);
    padding: 24px;
    border: 1px solid var(--border);
    border-radius: 16px;
}

/* INPUTS */

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input,
div[data-testid="stTextArea"] textarea {
    background: var(--input) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

/* PLACEHOLDERS */

input::placeholder,
textarea::placeholder {
    color: #9BAABD !important;
    -webkit-text-fill-color: #9BAABD !important;
}

/* SELECT BOXES */

div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
div[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: var(--input) !important;
    border-color: var(--border) !important;
}

div[data-testid="stSelectbox"] [data-baseweb="select"] *,
div[data-testid="stMultiSelect"] [data-baseweb="select"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* DROPDOWNS */

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background: var(--card) !important;
}

[role="option"] {
    color: #FFFFFF !important;
    background: var(--card) !important;
}

/* LABELS */

div[data-testid="stWidgetLabel"] p {
    color: var(--muted) !important;
    font-weight: 600 !important;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: #23866F !important;
    color: #FFFFFF !important;
    border: 1px solid #23866F !important;
    border-radius: 10px;
    font-weight: 650;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #176B59 !important;
    color: #FFFFFF !important;
}

/* TABLES */

div[data-testid="stDataFrame"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
}

/* CHART CONTAINERS */

[data-testid="stPlotlyChart"] {
    background: #151F30;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 10px;
}

/* TABS */

button[data-baseweb="tab"] {
    color: var(--muted) !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #55C5A5 !important;
}

/* ALERTS */

[data-testid="stAlert"] {
    background: #1C293B;
    border: 1px solid var(--border);
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
}

/* DIVIDERS */

hr {
    border-color: var(--border) !important;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------

CATEGORIES = [
    "Salary", "Food", "Rent", "Shopping", "Transport",
    "Entertainment", "Bills", "Healthcare", "Education",
    "Investment", "Travel", "Other"
]

TYPES = [
    "Income",
    "Expense",
    "Credit Card Purchase",
    "Credit Card Payment",
    "Money Borrowed",
    "Loan Repayment"
]

PAYMENTS = [
    "Cash", "UPI", "Debit Card",
    "Credit Card", "Bank Transfer", "Other"
]


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def money(value):
    return f"₹{float(value):,.2f}"


def style_chart(fig, height=340):

    fig.update_layout(
        template="plotly_dark",
        height=height,

        font=dict(
            family="Inter, Arial, sans-serif",
            size=13,
            color="#E8EEF7"
        ),

        title_font=dict(
            size=18,
            color="#FFFFFF"
        ),

        paper_bgcolor="#151F30",
        plot_bgcolor="#151F30",

        margin=dict(
            l=20, r=20, t=45, b=25
        ),

        legend=dict(
            font=dict(color="#E8EEF7"),
            bgcolor="rgba(21,31,48,0)"
        ),

        hoverlabel=dict(
            bgcolor="#263C50",
            font=dict(color="#FFFFFF")
        ),

        xaxis=dict(
            tickfont=dict(color="#B5C1D1"),
            title_font=dict(color="#E8EEF7"),
            gridcolor="#34445B",
            showline=False
        ),

        yaxis=dict(
            tickfont=dict(color="#B5C1D1"),
            title_font=dict(color="#E8EEF7"),
            gridcolor="#34445B",
            showline=False
        )
    )

    return fig


def refresh_data():
    return transaction_frame()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.title("💸 FinTrack")

    st.caption("Personal finance, made clear")

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Add Transaction",
            "Credit Management",
            "Transaction History",
            "Budgets",
            "Savings Goals"
        ]
    )

    st.divider()

    st.caption("Your data stays in a local SQLite database.")

    st.caption("Database: data/finance.db")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

tx = refresh_data()

cards, borrowings = liability_summary()

card_total = (
    float(cards["Outstanding"].sum())
    if not cards.empty else 0.0
)

borrow_total = (
    float(borrowings["Outstanding"].sum())
    if not borrowings.empty else 0.0
)


# ==================================================
# 1. DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("Financial Overview")

    st.caption(
        f"Your money at a glance · "
        f"{date.today().strftime('%d %B %Y')}"
    )

    s = financial_summary(tx)

    # KPI CARDS

    r1 = st.columns(3)

    r1[0].metric("Total Income", money(s["income"]))
    r1[1].metric("Total Expenses", money(s["expenses"]))
    r1[2].metric("Available Balance", money(s["balance"]))

    r2 = st.columns(4)

    r2[0].metric("Credit Outstanding", money(card_total))
    r2[1].metric("Borrowed Outstanding", money(borrow_total))
    r2[2].metric("Total Savings", money(s["savings"]))
    r2[3].metric("Savings Rate", f'{s["savings_rate"]:.1f}%')

    st.divider()

    monthly = monthly_frame(tx)

    # MONTHLY INCOME VS EXPENSES

    left, right = st.columns(2)

    with left:

        st.subheader("Monthly Income vs Expenses")

        if monthly.empty:

            st.info("No transaction data yet.")

        else:

            fig = px.bar(
                monthly,
                x="month",
                y=["Income", "Expenses"],
                barmode="group",
                color_discrete_sequence=[
                    "#73ECCC",
                    "#995A47"
                ],
                labels={
                    "value": "Amount (₹)",
                    "month": "Month",
                    "variable": "Metric"
                }
            )

            fig.update_layout(legend_title_text="")

            style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # CATEGORY-WISE EXPENSES

    with right:

        st.subheader("Expense Distribution")

        exp = (
            tx[
                tx.transaction_type.isin(
                    ["Expense", "Credit Card Purchase"]
                )
            ]
            if not tx.empty else tx
        )

        if exp.empty:

            st.info("Add expenses to see category distribution.")

        else:

            fig = px.pie(
                exp,
                names="category",
                values="amount",
                hole=0.58,
                color_discrete_sequence=[
                    "#401FFF",
                    "#D37052",
                    "#81A2E0",
                    "#E7D5A8",
                    "#8E64BB",
                    "#65B6E6",
                    "#BE8764",
                    "#55DA9B"
                ]
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont=dict(
                    color="#FFFFFF",
                    size=12
                )
            )

            style_chart(fig, 360)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # DAILY SPENDING TREND

    left, right = st.columns(2)

    with left:

        st.subheader("Daily Spending Trend")

        if tx.empty or exp.empty:

            st.info("No spending data yet.")

        else:

            daily = (
                prepare_transactions(exp)
                .groupby("day", as_index=False)
                .amount.sum()
            )

            fig = px.area(
                daily,
                x="day",
                y="amount",
                markers=True,
                labels={
                    "amount": "Spending (₹)",
                    "day": "Date"
                }
            )

            fig.update_traces(
                line=dict(
                    color="#5688DD",
                    width=3
                ),
                fillcolor="rgba(154,174,208,0.22)"
            )

            style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # MONTHLY SAVINGS TREND

    with right:

        st.subheader("Monthly Savings Trend")

        if monthly.empty:

            st.info("No savings data yet.")

        else:

            fig = px.line(
                monthly,
                x="month",
                y="Savings",
                markers=True,
                labels={
                    "Savings": "Savings (₹)",
                    "month": "Month"
                }
            )

            fig.update_traces(
                line=dict(
                    color="#8DBDB0",
                    width=3
                ),
                marker=dict(
                    size=8,
                    color="#75A99A"
                )
            )

            style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # PAYMENT METHOD DISTRIBUTION

    st.subheader("Payment Method Distribution")

    if tx.empty:

        st.info("No transactions yet.")

    else:

        pay = (
            tx[
                tx.transaction_type.isin(
                    ["Expense", "Credit Card Purchase"]
                )
            ]
            .groupby("payment_method", as_index=False)
            .amount.sum()
        )

        if pay.empty:

            st.info("No expense payments to chart.")

        else:

            fig = px.bar(
                pay,
                x="payment_method",
                y="amount",
                color="payment_method",
                labels={
                    "amount": "Spending (₹)",
                    "payment_method": "Payment method"
                },
                color_discrete_sequence=[
                    "#8DBDB0",
                    "#E9A995",
                    "#B7C4DD",
                    "#E7D5A8",
                    "#C8B9D8",
                    "#AFC7D5"
                ]
            )

            style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # FINANCIAL INSIGHTS

    st.subheader("Your Financial Insights")

    for insight in build_insights(tx):

        st.write("•", insight)


# ==================================================
# 2. ADD TRANSACTION
# ==================================================

elif page == "Add Transaction":

    st.title("Add a Transaction")

    st.caption(
        "Record income, spending, card activity or borrowed money. "
        "Entries are saved automatically to SQLite."
    )

    cards_df = get_cards()

    borrow_df = get_borrowings()

    with st.form(
        "transaction_form",
        clear_on_submit=True
    ):

        kind = st.selectbox(
            "Transaction Type",
            TYPES
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=100.0,
            step=100.0
        )

        description = st.text_input(
            "Description",
            placeholder="e.g. Monthly salary / Grocery shopping"
        )

        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        txn_date = st.date_input(
            "Date",
            value=date.today()
        )

        payment = st.selectbox(
            "Payment Method",
            PAYMENTS
        )

        notes = st.text_area(
            "Notes (optional)"
        )

        card_id = None

        borrowing_id = None

        # CREDIT CARD SELECTION

        if kind in (
            "Credit Card Purchase",
            "Credit Card Payment"
        ):

            if cards_df.empty:

                st.warning(
                    "Create a credit card account in Credit Management first."
                )

            else:

                options = {
                    f'{r["name"]} (limit {money(r["credit_limit"])})':
                    int(r["id"])
                    for _, r in cards_df.iterrows()
                }

                card_id = options[
                    st.selectbox(
                        "Credit Card Account",
                        list(options)
                    )
                ]

        # BORROWING SELECTION

        if kind in (
            "Money Borrowed",
            "Loan Repayment"
        ):

            if borrow_df.empty:

                st.warning(
                    "Create a borrowing record in Credit Management first."
                )

            else:

                options = {
                    f'{r["lender"]} — {r["description"]}':
                    int(r["id"])
                    for _, r in borrow_df.iterrows()
                }

                borrowing_id = options[
                    st.selectbox(
                        "Borrowing Record",
                        list(options)
                    )
                ]

        submitted = st.form_submit_button(
            "Save Transaction",
            type="primary",
            use_container_width=True
        )

        if submitted:

            try:

                if amount <= 0:
                    raise ValueError("Amount must be greater than zero.")

                if not description.strip():
                    raise ValueError("Please enter a description.")

                if kind in (
                    "Credit Card Purchase",
                    "Credit Card Payment"
                ) and card_id is None:

                    raise ValueError(
                        "Please create/select a credit card account first."
                    )

                if kind in (
                    "Money Borrowed",
                    "Loan Repayment"
                ) and borrowing_id is None:

                    raise ValueError(
                        "Please create/select a borrowing record first."
                    )

                add_transaction({
                    "transaction_type": kind,
                    "amount": amount,
                    "description": description.strip(),
                    "category": category,
                    "transaction_date": txn_date.isoformat(),
                    "payment_method": payment,
                    "notes": notes.strip(),
                    "credit_card_id": card_id,
                    "borrowing_id": borrowing_id
                })

                st.success(
                    "Transaction saved successfully!"
                )

                st.rerun()

            except Exception as e:

                st.error(str(e))


# ==================================================
# 3. CREDIT MANAGEMENT
# ==================================================

elif page == "Credit Management":

    st.title("Credit & Liabilities")

    st.caption(
        "Keep each credit card and borrowing record separate."
    )

    a, b = st.columns(2)

    # ADD CREDIT CARD

    with a:

        st.subheader("Add Credit Card")

        with st.form(
            "card_form",
            clear_on_submit=True
        ):

            name = st.text_input(
                "Card / Account Name",
                placeholder="e.g. HDFC Millennia"
            )

            limit = st.number_input(
                "Credit Limit (₹)",
                min_value=0.0,
                value=50000.0,
                step=1000.0
            )

            ok = st.form_submit_button(
                "Create Card"
            )

            if ok:

                try:

                    add_card(name, limit)

                    st.success("Card account created.")

                    st.rerun()

                except Exception as e:

                    st.error(str(e))

    # ADD BORROWING RECORD

    with b:

        st.subheader("Add Borrowing Record")

        with st.form(
            "borrow_form",
            clear_on_submit=True
        ):

            lender = st.text_input(
                "Lender",
                placeholder="e.g. Family / Bank"
            )

            desc = st.text_input(
                "Borrowing Description",
                placeholder="e.g. Emergency loan"
            )

            original = st.number_input(
                "Opening Amount (₹)",
                min_value=0.01,
                value=10000.0,
                step=500.0
            )

            borrowed_date = st.date_input(
                "Borrowed Date",
                value=date.today(),
                key="borrow_date"
            )

            ok2 = st.form_submit_button(
                "Create Borrowing Record"
            )

            if ok2:

                try:

                    add_borrowing(
                        lender,
                        desc,
                        original,
                        borrowed_date.isoformat()
                    )

                    st.success(
                        "Borrowing record created."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(str(e))

    st.divider()

    # DISPLAY CREDIT CARDS

    st.subheader("Credit Card Balances")

    if cards.empty:

        st.info("No cards created yet.")

    else:

        st.dataframe(
            cards,
            use_container_width=True,
            hide_index=True
        )

    # DISPLAY BORROWINGS

    st.subheader("Borrowed Money Balances")

    if borrowings.empty:

        st.info("No borrowing records created yet.")

    else:

        st.dataframe(
            borrowings,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Card purchases increase outstanding; card payments reduce it. "
        "Loan repayments reduce borrowing balances. "
        "Payments are not counted again as expenses."
    )


# ==================================================
# 4. TRANSACTION HISTORY
# ==================================================

elif page == "Transaction History":

    st.title("Transaction History")

    if tx.empty:

        st.info(
            "No transactions saved yet. "
            "Use Add Transaction to get started."
        )

    else:

        d1, d2, d3 = st.columns(3)

        search = d1.text_input(
            "Search Description / Notes"
        )

        kinds = d2.multiselect(
            "Transaction Type",
            sorted(tx.transaction_type.unique())
        )

        cats = d3.multiselect(
            "Category",
            sorted(tx.category.unique())
        )

        dates = pd.to_datetime(
            tx.transaction_date
        )

        start = st.date_input(
            "From Date",
            value=dates.min().date(),
            key="hist_from"
        )

        end = st.date_input(
            "To Date",
            value=dates.max().date(),
            key="hist_to"
        )

        filtered = tx.copy()

        filtered["transaction_date"] = pd.to_datetime(
            filtered.transaction_date
        )

        filtered = filtered[
            (filtered.transaction_date.dt.date >= start)
            &
            (filtered.transaction_date.dt.date <= end)
        ]

        if search:

            filtered = filtered[
                filtered.description.str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered.notes.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if kinds:

            filtered = filtered[
                filtered.transaction_type.isin(kinds)
            ]

        if cats:

            filtered = filtered[
                filtered.category.isin(cats)
            ]

        # Hide old friend column if it exists in an upgraded database.

        display_filtered = filtered.drop(
            columns=["created_at", "friend_name"],
            errors="ignore"
        )

        st.dataframe(
            display_filtered,
            use_container_width=True,
            hide_index=True
        )

        # CSV EXPORT

        export_filtered = filtered.drop(
            columns=["friend_name"],
            errors="ignore"
        )

        csv = export_filtered.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Filtered CSV",
            csv,
            "transactions.csv",
            "text/csv"
        )

        # EXCEL EXPORT

        try:

            import io

            buf = io.BytesIO()

            with pd.ExcelWriter(
                buf,
                engine="openpyxl"
            ) as writer:

                export_filtered.to_excel(
                    writer,
                    index=False
                )

            st.download_button(
                "Download Excel",
                buf.getvalue(),
                "transactions.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except ImportError:

            st.caption(
                "Install openpyxl to enable Excel export."
            )

        st.divider()

        # EDIT OR DELETE

        st.subheader("Edit or Delete a Transaction")

        ids = filtered.id.astype(int).tolist()

        if ids:

            selected = st.selectbox(
                "Select Transaction ID",
                ids
            )

            row = tx[tx.id == selected].iloc[0]

            with st.form("edit_form"):

                ek = st.selectbox(
                    "Type",
                    TYPES,
                    index=TYPES.index(row.transaction_type)
                )

                ea = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    value=float(row.amount),
                    step=100.0
                )

                ed = st.text_input(
                    "Description",
                    value=row.description
                )

                ec = st.selectbox(
                    "Category",
                    CATEGORIES,
                    index=(
                        CATEGORIES.index(row.category)
                        if row.category in CATEGORIES else 0
                    )
                )

                et = st.date_input(
                    "Date",
                    value=pd.to_datetime(
                        row.transaction_date
                    ).date()
                )

                ep = st.selectbox(
                    "Payment Method",
                    PAYMENTS,
                    index=(
                        PAYMENTS.index(row.payment_method)
                        if row.payment_method in PAYMENTS else 0
                    )
                )

                en = st.text_area(
                    "Notes",
                    value=row.notes or ""
                )

                cdf = get_cards()

                bdf = get_borrowings()

                card_options = {
                    f'{r["name"]} (#{int(r["id"])})':
                    int(r["id"])
                    for _, r in cdf.iterrows()
                }

                borrow_options = {
                    f'{r["lender"]} — {r["description"]} (#{int(r["id"])})':
                    int(r["id"])
                    for _, r in bdf.iterrows()
                }

                card_labels = list(card_options)

                borrow_labels = list(borrow_options)

                current_card = next(
                    (
                        k for k, v in card_options.items()
                        if v == row.credit_card_id
                    ),
                    None
                )

                current_borrow = next(
                    (
                        k for k, v in borrow_options.items()
                        if v == row.borrowing_id
                    ),
                    None
                )

                ecid = st.selectbox(
                    "Credit Card (if applicable)",
                    ["None"] + card_labels,
                    index=(
                        card_labels.index(current_card) + 1
                        if current_card else 0
                    )
                )

                ebid = st.selectbox(
                    "Borrowing Record (if applicable)",
                    ["None"] + borrow_labels,
                    index=(
                        borrow_labels.index(current_borrow) + 1
                        if current_borrow else 0
                    )
                )

                save = st.form_submit_button(
                    "Save Changes"
                )

                if save:

                    try:

                        update_transaction(
                            selected,
                            {
                                "transaction_type": ek,
                                "amount": ea,
                                "description": ed,
                                "category": ec,
                                "transaction_date": et.isoformat(),
                                "payment_method": ep,
                                "notes": en,
                                "credit_card_id": card_options.get(ecid),
                                "borrowing_id": borrow_options.get(ebid)
                            }
                        )

                        st.success(
                            "Transaction updated successfully."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(str(e))

            # DELETE INDIVIDUAL ENTRY

            st.warning(
                "Deleting an entry permanently removes it from your database."
            )

            confirm_delete = st.checkbox(
                f"I confirm permanent deletion of transaction #{selected}"
            )

            if st.button(
                "Delete This Transaction",
                type="secondary",
                disabled=not confirm_delete
            ):

                delete_transaction(selected)

                st.success(
                    f"Transaction #{selected} deleted successfully."
                )

                st.rerun()


# ==================================================
# 5. BUDGET MANAGEMENT
# ==================================================

elif page == "Budgets":

    st.title("Monthly Budgets")

    st.caption(
        "Set a budget for each category and monitor actual spending."
    )

    with st.form(
        "budget_form",
        clear_on_submit=True
    ):

        month = st.text_input(
            "Month (YYYY-MM)",
            value=date.today().strftime("%Y-%m")
        )

        cat = st.selectbox(
            "Category",
            CATEGORIES
        )

        amt = st.number_input(
            "Budget Amount (₹)",
            min_value=0.01,
            value=5000.0,
            step=500.0
        )

        save = st.form_submit_button(
            "Save / Update Budget"
        )

        if save:

            try:

                if (
                    len(month) != 7
                    or month[4] != "-"
                    or not month[:4].isdigit()
                    or not month[5:].isdigit()
                ):

                    raise ValueError(
                        "Month must use YYYY-MM format."
                    )

                save_budget(
                    month,
                    cat,
                    amt
                )

                st.success("Budget saved successfully.")

                st.rerun()

            except Exception as e:

                st.error(str(e))

    budgets = query_df(
        "SELECT * FROM budgets ORDER BY month DESC, category"
    )

    selected_month = st.selectbox(
        "View Month",
        sorted(
            budgets.month.unique(),
            reverse=True
        )
        if not budgets.empty
        else [date.today().strftime("%Y-%m")]
    )

    status = budget_status(
        tx,
        budgets,
        selected_month
    )

    if status.empty:

        st.info(
            "No budgets for this month yet."
        )

    else:

        for _, r in status.iterrows():

            st.write(
                f"**{r['category']}** — "
                f"{money(r['spent'])} of "
                f"{money(r['budget'])} "
                f"({r['utilization_pct']:.1f}%) · "
                f"{r['status']}"
            )

            st.progress(
                min(
                    float(r["utilization_pct"]) / 100,
                    1.0
                )
            )

            if r["utilization_pct"] > 100:

                st.error(
                    f"{r['category']} budget exceeded by "
                    f"{money(r['spent'] - r['budget'])}."
                )

        st.dataframe(
            status,
            use_container_width=True,
            hide_index=True
        )

    if not budgets.empty:

        st.subheader("Saved Budgets")

        st.dataframe(
            budgets,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# 6. SAVINGS GOALS
# ==================================================

elif page == "Savings Goals":

    st.title("Savings Goals")

    with st.form(
        "goal_form",
        clear_on_submit=True
    ):

        name = st.text_input(
            "Goal Name",
            placeholder="e.g. Emergency Fund"
        )

        target = st.number_input(
            "Target Amount (₹)",
            min_value=0.01,
            value=100000.0,
            step=1000.0
        )

        current = st.number_input(
            "Already Saved (₹)",
            min_value=0.0,
            value=0.0,
            step=500.0
        )

        target_date = st.date_input(
            "Target Date",
            value=date.today(),
            key="goal_date"
        )

        ok = st.form_submit_button(
            "Create Savings Goal"
        )

        if ok:

            try:

                save_goal(
                    name,
                    target,
                    current,
                    target_date.isoformat()
                )

                st.success(
                    "Savings goal created successfully."
                )

                st.rerun()

            except Exception as e:

                st.error(str(e))

    goals = query_df(
        "SELECT * FROM savings_goals ORDER BY target_date"
    )

    if goals.empty:

        st.info(
            "Create your first savings goal above."
        )

    else:

        for _, g in goals.iterrows():

            pct = min(
                float(g.current_amount)
                / float(g.target_amount),
                1.0
            )

            st.subheader(g["name"])

            st.write(
                f"{money(g.current_amount)} saved of "
                f"{money(g.target_amount)} · "
                f"{pct * 100:.1f}% complete"
            )

            st.progress(pct)

            st.caption(
                f"Remaining: "
                f"{money(max(0, g.target_amount - g.current_amount))} "
                f"· Target date: {g.target_date or 'Not set'}"
            )

        st.subheader("Update Goal Progress")

        goal_id = st.selectbox(
            "Goal",
            goals.id.astype(int).tolist(),
            format_func=lambda x: goals.loc[
                goals.id == x, "name"
            ].iloc[0]
        )

        current_value = float(
            goals.loc[
                goals.id == goal_id,
                "current_amount"
            ].iloc[0]
        )

        new_value = st.number_input(
            "New Total Saved Amount (₹)",
            min_value=0.0,
            value=current_value,
            step=500.0
        )

        if st.button("Update Progress"):

            update_goal(
                goal_id,
                new_value
            )

            st.success(
                "Goal progress updated successfully."
            )

            st.rerun()