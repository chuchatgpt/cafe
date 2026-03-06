# 系統設計文件 (SDD)：咖啡店財務健康管家 (CafeFinance Pro) - V1.0 技術落地版

**版本：** v1.0 (實作記錄)  
**狀態：** 已完工 (Completed)  

---

## 1. 系統目錄結構
```text
/Workshop
├── app.py              # 前端 UI 與 頁面導覽邏輯 (Streamlit)
├── database.py         # SQLAlchemy 模型定義與資料庫初始化
├── logic.py            # 核心財務計算與 CRUD 業務邏輯
├── requirements.txt    # 套件依賴列表
├── cafefinance.db      # SQLite 本地資料庫檔案 (自動產生)
└── uploads/            # 收據憑證儲存目錄
```

---

## 2. 資料庫架構 (Database Schema)

### 2.1 Table: `sales` (營收)
- `id`: Integer (PK)
- `date`: Date
- `amount`: Float
- `cash_amount`: Float (現金)
- `digital_amount`: Float (數位/刷卡)
- `category`: String (銷售類別)

### 2.2 Table: `expenses` (支出)
- `id`: Integer (PK)
- `date`: Date
- `amount`: Float
- `category`: String (類別：進貨, 租金, 水電等)
- `supplier_id`: Integer (FK to `suppliers.id`)
- `receipt_path`: String (憑證檔案路徑)
- `is_recurring`: Boolean (是否為固定/循環支出)

### 2.3 Table: `employees` (員工)
- `id`: Integer (PK)
- `name`: String
- `hourly_rate`: Float (時薪)
- `base_salary`: Float (底薪)

### 2.4 Table: `suppliers` (供應商)
- `id`: Integer (PK)
- `name`: String
- `contact_person`: String
- `phone`: String
- `item_type`: String

---

## 3. 核心邏輯函數 (Core Functions)

### 3.1 財務分析 (`logic.py`)
- `get_dashboard_summary(db, year, month)`: 整合指定月份的營收與支出，計算總額、淨利與營業稅預留。
- `get_expense_breakdown(db, year, month)`: 使用 Pandas 進行類別聚合計算，提供圖表數據。
- `check_upcoming_payments(db)`: 過濾所有標記為 `is_recurring` 的支出，產生儀表板警告。

### 3.2 人事薪資 (`logic.py`)
- `calculate_payroll(employee, total_hours)`: 實作公式 `底薪 + (時薪 * 工時)`。

### 3.3 資料存儲與安全 (`database.py`)
- `init_db()`: 自動檢查並建立資料表與目錄。
- `save_upload_file(file)`: 處理上傳檔案，採用 `timestamp_filename` 格式，確保唯一性。

---

## 4. 關鍵互動流程實作細節

1. **營收錄入**：透過 Streamlit 的 `st.form` 批次提交資料，避免頁面反覆刷新。
2. **圖表呈現**：透過 `st.plotly_chart` 渲染動態圓餅圖，支援滑鼠懸停顯示細節。
3. **憑證檢視**：支出錄入後，其路徑儲存於資料庫，未來可進一步擴充照片預覽功能。

---

## 5. 開發版本差異 (V1 vs Draft)
- **架構優化**：將 UI (app.py) 與 邏輯 (logic.py) 分離，提升程式碼可維護性。
- **日期處理**：引入 `calendar` 模組，動態判定各月天數，確保數據查詢範圍精確。
- **UI 框架**：從原案的 React 簡化為 Streamlit，極大提升了開發速度與 AI 輔助效率。

---
*文件完結*
