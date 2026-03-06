from database import SessionLocal, init_db
import logic
from datetime import datetime, date

# 初始化資料庫
init_db()
db = SessionLocal()

def seed():
    # 1. 新增員工
    print("正在新增測試員工...")
    logic.add_employee(db, "王小明 (兼職)", 185, 0)
    logic.add_employee(db, "李美華 (正職)", 0, 36000)

    # 2. 新增供應商
    print("正在新增測試供應商...")
    s1 = logic.add_supplier(db, "鮮乳坊", "張先生", "0912-345678", "鮮乳")
    s2 = logic.add_supplier(db, "精品豆批發", "陳小姐", "0987-654321", "生豆")

    # 3. 新增營收 (本月每天隨機金額)
    print("正在新增本月營收數據...")
    today = datetime.now()
    for d in range(1, today.day + 1):
        logic.add_sale(db, date(today.year, today.month, d), 3500 + (d * 100), 1000, 2500, "一般飲品")

    # 4. 新增支出
    print("正在新增測試支出數據...")
    # 進貨
    logic.add_expense(db, date(today.year, today.month, 5), 5000, "進貨", s2.id, None, False)
    logic.add_expense(db, date(today.year, today.month, 10), 2200, "進貨", s1.id, None, False)
    # 固定支出
    logic.add_expense(db, date(today.year, today.month, 1), 25000, "租金", None, None, True)
    logic.add_expense(db, date(today.year, today.month, 15), 3200, "水電費", None, None, True)

    print("--- 測試資料新增完成！ ---")
    print("請開啟瀏覽器查看儀表板。")

if __name__ == "__main__":
    seed()
    db.close()
