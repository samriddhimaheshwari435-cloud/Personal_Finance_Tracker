from pathlib import Path
import sqlite3
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent / "data" / "finance.db"

@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS credit_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            credit_limit REAL NOT NULL DEFAULT 0 CHECK(credit_limit >= 0),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS borrowings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lender TEXT NOT NULL,
            description TEXT DEFAULT '',
            original_amount REAL NOT NULL CHECK(original_amount > 0),
            borrowed_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN
              ('Income','Expense','Credit Card Purchase','Credit Card Payment','Money Borrowed','Loan Repayment')),
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            transaction_date TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            notes TEXT DEFAULT '',
            credit_card_id INTEGER,
            borrowing_id INTEGER,
            friend_name TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(credit_card_id) REFERENCES credit_cards(id) ON DELETE SET NULL,
            FOREIGN KEY(borrowing_id) REFERENCES borrowings(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            UNIQUE(month, category)
        );
        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            target_amount REAL NOT NULL CHECK(target_amount > 0),
            current_amount REAL NOT NULL DEFAULT 0 CHECK(current_amount >= 0),
            target_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
        CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(transaction_type);
        """)

    # Backward-compatible migration for databases created by earlier versions.
    with get_connection() as conn:
        columns = [row["name"] for row in conn.execute("PRAGMA table_info(transactions)").fetchall()]
        if "friend_name" not in columns:
            conn.execute("ALTER TABLE transactions ADD COLUMN friend_name TEXT DEFAULT ''")


def query_df(sql, params=()):
    import pandas as pd
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def execute(sql, params=()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        return cur.lastrowid

def get_cards():
    return query_df("SELECT * FROM credit_cards ORDER BY name")

def get_borrowings():
    return query_df("SELECT * FROM borrowings ORDER BY borrowed_date DESC")

def add_transaction(data):
    allowed = {'transaction_type','amount','description','category','transaction_date',
               'payment_method','notes','credit_card_id','borrowing_id','friend_name'}
    payload = {k: data.get(k) for k in allowed}
    if not payload['description'] or not payload['category']:
        raise ValueError("Description and category are required.")
    if payload['amount'] is None or float(payload['amount']) <= 0:
        raise ValueError("Amount must be greater than zero.")
    if payload['transaction_type'] in ('Credit Card Purchase','Credit Card Payment') and not payload['credit_card_id']:
        raise ValueError("Choose a credit card account for this transaction.")
    if payload['transaction_type'] in ('Money Borrowed','Loan Repayment') and not payload['borrowing_id']:
        raise ValueError("Choose a borrowing record for this transaction.")
    cols = ",".join(payload.keys())
    marks = ",".join("?" for _ in payload)
    return execute(f"INSERT INTO transactions ({cols}) VALUES ({marks})", tuple(payload.values()))

def update_transaction(transaction_id, data):
    allowed = ['transaction_type','amount','description','category','transaction_date',
               'payment_method','notes','credit_card_id','borrowing_id','friend_name']
    vals = [data.get(k) for k in allowed]
    if not vals[1] or float(vals[1]) <= 0:
        raise ValueError("Amount must be greater than zero.")
    if not vals[2] or not vals[3]:
        raise ValueError("Description and category are required.")
    assignments = ",".join(f"{k}=?" for k in allowed)
    execute(f"UPDATE transactions SET {assignments} WHERE id=?", vals + [transaction_id])

def delete_transaction(transaction_id):
    execute("DELETE FROM transactions WHERE id=?", (int(transaction_id),))

def transaction_frame():
    return query_df("""
      SELECT t.*, c.name AS card_name, b.lender AS lender_name
      FROM transactions t
      LEFT JOIN credit_cards c ON c.id=t.credit_card_id
      LEFT JOIN borrowings b ON b.id=t.borrowing_id
      ORDER BY t.transaction_date DESC, t.id DESC
    """)

def liability_summary():
    cards = get_cards()
    borrows = get_borrowings()
    tx = transaction_frame()
    card_rows = []
    for _, c in cards.iterrows():
        related = tx[tx.credit_card_id == c.id]
        purchases = related.loc[related.transaction_type == "Credit Card Purchase", "amount"].sum()
        payments = related.loc[related.transaction_type == "Credit Card Payment", "amount"].sum()
        card_rows.append({"Account": c["name"], "Credit limit": c["credit_limit"],
                          "Outstanding": max(0.0, float(purchases-payments))})
    borrow_rows = []
    for _, b in borrows.iterrows():
        related = tx[tx.borrowing_id == b.id]
        borrowed = related.loc[related.transaction_type == "Money Borrowed", "amount"].sum()
        repayments = related.loc[related.transaction_type == "Loan Repayment", "amount"].sum()
        # Original amount is the opening principal; subsequent Money Borrowed rows add to it.
        outstanding = max(0.0, float(b.original_amount + borrowed - repayments))
        borrow_rows.append({"Lender": b["lender"], "Description": b["description"],
                            "Original": b["original_amount"], "Outstanding": outstanding})
    import pandas as pd
    return pd.DataFrame(card_rows), pd.DataFrame(borrow_rows)

def add_card(name, credit_limit):
    if not name.strip() or credit_limit < 0:
        raise ValueError("Enter a card name and a non-negative limit.")
    return execute("INSERT INTO credit_cards(name,credit_limit) VALUES(?,?)", (name.strip(), float(credit_limit)))

def add_borrowing(lender, description, amount, borrowed_date):
    if not lender.strip() or amount <= 0:
        raise ValueError("Enter a lender and an amount greater than zero.")
    return execute("INSERT INTO borrowings(lender,description,original_amount,borrowed_date) VALUES(?,?,?,?)",
                   (lender.strip(), description, float(amount), borrowed_date))

def save_budget(month, category, amount):
    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")
    execute("""INSERT INTO budgets(month,category,amount) VALUES(?,?,?)
               ON CONFLICT(month,category) DO UPDATE SET amount=excluded.amount""",
            (month, category, float(amount)))

def save_goal(name, target, current, target_date):
    if not name.strip() or target <= 0 or current < 0:
        raise ValueError("Enter a goal name, positive target and non-negative saved amount.")
    execute("INSERT INTO savings_goals(name,target_amount,current_amount,target_date) VALUES(?,?,?,?)",
            (name.strip(), float(target), float(current), target_date))

def update_goal(goal_id, current):
    if current < 0:
        raise ValueError("Saved amount cannot be negative.")
    execute("UPDATE savings_goals SET current_amount=? WHERE id=?", (float(current), int(goal_id)))
