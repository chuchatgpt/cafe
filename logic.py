from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import Sale, Expense, Employee, Supplier, SessionLocal
import pandas as pd

# --- 營收相關邏輯 ---

def add_sale(db: Session, date, amount, cash_amount, digital_amount, category):
    new_sale = Sale(
        date=date,
        amount=amount,
        cash_amount=cash_amount,
        digital_amount=digital_amount,
        category=category
    )
    db.add(new_sale)
    db.commit()
    db.refresh(new_sale)
    return new_sale

def get_all_sales(db: Session):
    return db.query(Sale).order_by(Sale.date.desc()).all()

# --- 支出相關邏輯 ---

def add_expense(db: Session, date, amount, category, supplier_id, receipt_path, is_recurring):
    new_expense = Expense(
        date=date,
        amount=amount,
        category=category,
        supplier_id=supplier_id,
        receipt_path=receipt_path,
        is_recurring=is_recurring
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

def get_all_expenses(db: Session):
    return db.query(Expense).order_by(Expense.date.desc()).all()

# --- 員工與薪資相關邏輯 ---

def add_employee(db: Session, name, hourly_rate, base_salary):
    new_emp = Employee(name=name, hourly_rate=hourly_rate, base_salary=base_salary)
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return new_emp

def get_all_employees(db: Session):
    return db.query(Employee).all()

def calculate_payroll(employee: Employee, total_hours=0):
    """計算月薪 (月薪底薪 + 時薪 * 總工時)"""
    return employee.base_salary + (employee.hourly_rate * total_hours)

# --- 供應商相關邏輯 ---

def add_supplier(db: Session, name, contact_person, phone, item_type):
    new_sup = Supplier(name=name, contact_person=contact_person, phone=phone, item_type=item_type)
    db.add(new_sup)
    db.commit()
    db.refresh(new_sup)
    return new_sup

def get_all_suppliers(db: Session):
    return db.query(Supplier).all()

import calendar

# --- 財務分析邏輯 ---

def get_dashboard_summary(db: Session, year=None, month=None):
    """取得指定月份的財務概況"""
    if not year or not month:
        now = datetime.now()
        year, month = now.year, now.month
    
    # 取得該月最後一天
    last_day = calendar.monthrange(year, month)[1]
    start_date = datetime(year, month, 1)
    end_date = datetime(year, month, last_day)
    
    # 讀取營收
    sales_query = db.query(Sale).filter(
        Sale.date >= start_date,
        Sale.date <= end_date
    ).all()
    
    # 讀取支出
    expenses_query = db.query(Expense).filter(
        Expense.date >= start_date,
        Expense.date <= end_date
    ).all()
    
    total_revenue = sum([s.amount for s in sales_query])
    total_expense = sum([e.amount for e in expenses_query])
    net_profit = total_revenue - total_expense
    tax_provision = total_revenue * 0.05  # 5% 營業稅預留
    
    return {
        "total_revenue": total_revenue,
        "total_expense": total_expense,
        "net_profit": net_profit,
        "tax_provision": tax_provision
    }

def get_expense_breakdown(db: Session, year, month):
    """取得支出類別分佈 (用於圓餅圖)"""
    last_day = calendar.monthrange(year, month)[1]
    expenses = db.query(Expense).filter(
        Expense.date >= datetime(year, month, 1),
        Expense.date <= datetime(year, month, last_day)
    ).all()
    
    if not expenses:
        return pd.DataFrame(columns=["category", "amount"])
    
    data = [{"category": e.category, "amount": e.amount} for e in expenses]
    df = pd.DataFrame(data)
    return df.groupby("category")["amount"].sum().reset_index()

def check_upcoming_payments(db: Session, days=7):
    """檢查未來幾天內的固定支出或稅金提醒"""
    # 這裡實作一個簡單的邏輯：回傳所有標記為 is_recurring 的近期支出
    # 或者根據固定週期判斷。MVP 先以列表呈現所有 is_recurring 項目。
    return db.query(Expense).filter(Expense.is_recurring == True).all()
