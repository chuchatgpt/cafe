import unittest
from database import SessionLocal, init_db, Sale, Expense, Employee
import logic
from datetime import date
import os

class TestCafeFinanceLogic(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # 建立測試用的資料庫 (或直接使用現有的進行簡易測試)
        init_db()
        cls.db = SessionLocal()

    def test_payroll_calculation(self):
        """測試薪資計算"""
        emp = Employee(name="Test Emp", hourly_rate=200, base_salary=10000)
        # 10000 (底薪) + 200 * 10 (小時) = 12000
        salary = logic.calculate_payroll(emp, 10)
        self.assertEqual(salary, 12000)

    def test_tax_provision_calculation(self):
        """測試 5% 營業稅預留計算"""
        # 假設今日有一筆 $1000 營收
        today = date.today()
        logic.add_sale(self.db, today, 1000.0, 500.0, 500.0, "測試類別")
        
        summary = logic.get_dashboard_summary(self.db, today.year, today.month)
        # 總營收 $1000 的 5% 應為 $50
        self.assertEqual(summary['tax_provision'], 50.0)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

if __name__ == '__main__':
    unittest.main()
