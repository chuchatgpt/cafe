import streamlit as st
from database import init_db, SessionLocal, save_upload_file
import logic
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- 初始化 ---
init_db()

st.set_page_config(page_title="CafeFinance Pro", layout="wide", page_icon="☕")

# --- 側邊欄導覽 ---
st.sidebar.title("☕ CafeFinance Pro")
menu = st.sidebar.radio(
    "功能選單",
    ["🏠 財務儀表板", "💰 營收錄入", "💸 支出錄入", "👥 人事管理", "📒 供應商管理"]
)

db = SessionLocal()

# --- 🏠 財務儀表板 ---
if menu == "🏠 財務儀表板":
    st.title("🏠 財務儀表板")
    
    # 時間篩選 (預設當月)
    now = datetime.now()
    col1, col2 = st.columns(2)
    year = col1.selectbox("年份", range(now.year-2, now.year+2), index=2)
    month = col2.selectbox("月份", range(1, 13), index=now.month-1)
    
    summary = logic.get_dashboard_summary(db, year, month)
    
    # 關鍵指標
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("總營收", f"${summary['total_revenue']:,.0f}")
    m2.metric("總支出", f"${summary['total_expense']:,.0f}")
    m3.metric("本月淨利", f"${summary['net_profit']:,.0f}", delta=None)
    m4.metric("營業稅預留 (5%)", f"${summary['tax_provision']:,.0f}")
    
    # 損益平衡進度條 (假設損益平衡點目標為 100,000，實際開發可讓用戶設定)
    st.subheader("損益平衡追蹤")
    target = 100000 
    progress = min(summary['total_revenue'] / target, 1.0) if target > 0 else 0
    st.progress(progress)
    st.write(f"目前營收已達成損益平衡目標的 {progress*100:.1f}% (目標: ${target:,.0f})")
    
    # 圖表
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("成本佔比圓餅圖")
        df_breakdown = logic.get_expense_breakdown(db, year, month)
        if not df_breakdown.empty:
            fig = px.pie(df_breakdown, values='amount', names='category', hole=.3)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("本月尚無支出數據")
            
    with c2:
        st.subheader("付款提醒")
        reminders = logic.check_upcoming_payments(db)
        if reminders:
            for r in reminders:
                st.warning(f"🔔 固定支出提醒：{r.category} - ${r.amount:,.0f} (日期: {r.date})")
        else:
            st.success("目前無緊急付款提醒")

# --- 💰 營收錄入 ---
elif menu == "💰 營收錄入":
    st.title("💰 營收錄入")
    
    with st.form("sale_form", clear_on_submit=True):
        date = st.date_input("日期", value=datetime.now())
        amount = st.number_input("總營收金額", min_value=0.0, step=100.0)
        cash_amount = st.number_input("現金收入", min_value=0.0, step=100.0)
        digital_amount = st.number_input("行動支付/信用卡", min_value=0.0, step=100.0)
        category = st.selectbox("銷售類點", ["一般飲品", "精品咖啡豆", "手工甜點", "其他"])
        
        submitted = st.form_submit_button("儲存營收紀錄")
        if submitted:
            logic.add_sale(db, date, amount, cash_amount, digital_amount, category)
            st.success("營收紀錄已儲存！")
    
    st.subheader("最近營收紀錄")
    sales = logic.get_all_sales(db)
    if sales:
        df_sales = pd.DataFrame([{
            "日期": s.date, "總額": s.amount, "現金": s.cash_amount, "數位": s.digital_amount, "類別": s.category
        } for s in sales])
        st.dataframe(df_sales, use_container_width=True)

# --- 💸 支出錄入 ---
elif menu == "💸 支出錄入":
    st.title("💸 支出錄入")
    
    suppliers = logic.get_all_suppliers(db)
    sup_options = {s.name: s.id for s in suppliers}
    
    with st.form("expense_form", clear_on_submit=True):
        date = st.date_input("日期", value=datetime.now())
        amount = st.number_input("支出金額", min_value=0.0, step=100.0)
        category = st.selectbox("支出類別", ["進貨", "租金", "水電費", "薪資", "行銷", "雜項"])
        supplier_name = st.selectbox("供應商", options=list(sup_options.keys()) + ["無/其他"])
        uploaded_file = st.file_uploader("上傳憑證/照片", type=["jpg", "png", "jpeg"])
        is_recurring = st.checkbox("設為固定支出 (每月重複)")
        
        submitted = st.form_submit_button("儲存支出紀錄")
        if submitted:
            sup_id = sup_options.get(supplier_name)
            receipt_path = save_upload_file(uploaded_file)
            logic.add_expense(db, date, amount, category, sup_id, receipt_path, is_recurring)
            st.success("支出紀錄已儲存！")
            
    st.subheader("最近支出紀錄")
    expenses = logic.get_all_expenses(db)
    if expenses:
        # 簡單呈現，實際可加入更多細節
        df_exp = pd.DataFrame([{
            "日期": e.date, "金額": e.amount, "類別": e.category, "固定支出": "是" if e.is_recurring else "否"
        } for e in expenses])
        st.dataframe(df_exp, use_container_width=True)

# --- 👥 人事管理 ---
elif menu == "👥 人事管理":
    st.title("👥 人事管理")
    
    tab1, tab2 = st.tabs(["員工清單", "新增員工"])
    
    with tab1:
        employees = logic.get_all_employees(db)
        if employees:
            for emp in employees:
                with st.expander(f"👤 {emp.name}"):
                    st.write(f"時薪: ${emp.hourly_rate} | 月薪底薪: ${emp.base_salary}")
                    hours = st.number_input(f"輸入 {emp.name} 本月工時", min_value=0.0, key=f"hours_{emp.id}")
                    salary = logic.calculate_payroll(emp, hours)
                    st.info(f"預計應付薪資: ${salary:,.0f}")
        else:
            st.info("尚無員工資料")
            
    with tab2:
        with st.form("emp_form"):
            name = st.text_input("員工姓名")
            h_rate = st.number_input("時薪 (兼職)", min_value=0.0)
            b_salary = st.number_input("月薪底薪 (正職)", min_value=0.0)
            if st.form_submit_button("新增員工"):
                logic.add_employee(db, name, h_rate, b_salary)
                st.success(f"已新增員工: {name}")

# --- 📒 供應商管理 ---
elif menu == "📒 供應商管理":
    st.title("📒 供應商管理")
    
    tab1, tab2 = st.tabs(["供應商清單", "新增供應商"])
    
    with tab1:
        suppliers = logic.get_all_suppliers(db)
        if suppliers:
            for s in suppliers:
                with st.expander(f"📦 {s.name}"):
                    st.write(f"聯絡人: {s.contact_person}")
                    st.write(f"電話: {s.phone}")
                    st.write(f"主營項目: {s.item_type}")
                    if st.button(f"撥打電話 ({s.name})", key=f"call_{s.id}"):
                        st.success(f"正在撥打 {s.phone}...")
        else:
            st.info("尚無供應商資料")
            
    with tab2:
        with st.form("sup_form"):
            name = st.text_input("廠商名稱")
            contact = st.text_input("聯絡人")
            phone = st.text_input("電話")
            item_type = st.text_input("供應項目 (如：鮮乳)")
            if st.form_submit_button("新增供應商"):
                logic.add_supplier(db, name, contact, phone, item_type)
                st.success(f"已新增供應商: {name}")

db.close()
