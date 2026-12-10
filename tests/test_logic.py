import unittest
import pandas as pd
from analytics import financial_summary, monthly_frame, budget_status

class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame([
            {"transaction_type":"Income","amount":60000,"transaction_date":"2026-12-01","category":"Salary"},
            {"transaction_type":"Expense","amount":12000,"transaction_date":"2026-12-02","category":"Rent"},
            {"transaction_type":"Credit Card Purchase","amount":3000,"transaction_date":"2026-12-03","category":"Shopping"},
            {"transaction_type":"Credit Card Payment","amount":1500,"transaction_date":"2026-12-04","category":"Bills"},
            {"transaction_type":"Money Borrowed","amount":5000,"transaction_date":"2026-12-05","category":"Other"},
            {"transaction_type":"Loan Repayment","amount":1000,"transaction_date":"2026-12-06","category":"Other"},
        ])
    def test_summary_excludes_liability_movements(self):
        result = financial_summary(self.df)
        self.assertEqual(result["income"],60000)
        self.assertEqual(result["expenses"],15000)
        self.assertEqual(result["savings"],45000)
        self.assertEqual(result["savings_rate"],75)
    def test_empty_summary(self):
        self.assertEqual(financial_summary(pd.DataFrame())["income"],0)
    def test_monthly(self):
        m = monthly_frame(self.df)
        self.assertEqual(len(m),1)
        self.assertEqual(m.iloc[0]["Savings"],45000)
    def test_budget(self):
        budgets=pd.DataFrame([{"month":"2026-12","category":"Rent","amount":10000}])
        result=budget_status(self.df,budgets,"2026-12")
        self.assertEqual(result.iloc[0]["status"],"Over budget")

if __name__ == "__main__":
    unittest.main()
