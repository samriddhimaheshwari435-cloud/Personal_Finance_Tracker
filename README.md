# 💸 FinTrack – Personal Finance Tracker

**FinTrack** is a personal finance management application developed using Python and Streamlit. It helps users record income and expenses, manage credit cards and borrowings, monitor budgets, and track savings goals through an interactive financial dashboard.

The application uses SQLite for local data storage and Plotly for interactive financial visualizations.

## 📊 Application Screenshots

### 1. Financial Dashboard
Get an overview of your income, expenses, balance, liabilities, and financial trends.

<img src="screenshots/Dashboard.png" width="900" alt="FinTrack Dashboard">

### 2. Transaction History
Record income, expenses, credit card purchases, payments, borrowings, and loan repayments.

<img src="screenshots/History_Dashboard.png" width="900" alt="Add Transaction">


## ✨ Key Features

- **Interactive Dashboard:** Financial summaries and visual insights.
- **Income and Expense Tracking:** Record and categorize financial transactions.
- **Credit Card Management:** Track credit limits, purchases, payments, and outstanding balances.
- **Borrowing Management:** Maintain borrowing records and monitor repayments.
- **Transaction History:** Search and filter financial records.
- **Budget Tracking:** Set monthly budgets and monitor category-wise spending.
- **Savings Goals:** Create financial goals and track savings progress.
- **Local Database:** Store financial information using SQLite.

## 🛠️ Technologies Used

| Technology | Application |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web application |
| SQLite | Database management |
| Pandas | Data manipulation and analysis |
| Plotly | Interactive charts and visualizations |
| NumPy | Numerical operations |

## 📁 Project Structure

```text
FinTrack/
│
├── app.py
├── db.py
├── analytics.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── finance.db
│
└── screenshots/
    ├── dashboard.png
    ├── transaction_history.png
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/FinTrack.git
```

### Step 2: Open the Project Folder

```bash
cd FinTrack
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 🗄️ Database Management

FinTrack uses SQLite to store financial information locally.

The database manages:
- Financial transactions
- Credit card accounts
- Borrowing records
- Monthly budgets
- Savings goals

The database is initialized by the application and stored in the `data/` directory.

## 🎯 Project Objectives

- Develop a practical personal finance management application.
- Apply Python and SQL concepts in a real-world project.
- Build interactive financial dashboards.
- Analyze income, expenses, and spending patterns.
- Understand database integration with Python.
- Present financial information through meaningful visualizations.

## 🚀 Future Enhancements

- User authentication and multiple accounts.
- PDF financial report generation.
- Advanced spending analysis and forecasting.
- Automated monthly financial summaries.
- Cloud database integration.

## 👨‍💻 Author

**Samriddhi Maheshwari**

Aspiring Data Analyst

**Skills:** Python | SQL | Excel | Power BI | Data Analysis | Data Visualization

---

⭐ If you find this project interesting, consider giving the repository a star!
