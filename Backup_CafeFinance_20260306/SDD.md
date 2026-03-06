這是一份針對「咖啡店財務健康管家 (CafeFinance Pro)」MVP 階段所設計的系統設計文件 (SDD)。本文件採用 **Python + Streamlit + SQLite** 的輕量化架構，旨在讓初學者能透過 AI 輔助快速完成開發並在本地端運行。

---

# 系統設計文件 (SDD)：咖啡店財務健康管家 (CafeFinance Pro)

**版本：** v1.0 (精簡開發版)  
**狀態：** 實作準備 (Ready for Implementation)  
**目標：** 針對獨立咖啡店主提供輕量化財務管理解決方案

---

## 1. 簡介

### 1.1 專案概述
「咖啡店財務健康管家 (CafeFinance Pro)」是一個專為新手咖啡店老闆設計的財務管理工具。它解決了傳統 POS 系統缺乏支出管理、以及專業會計軟體過於複雜的問題。本專案透過直觀的 Web 介面，協助用戶紀錄營收、管理支出與憑證、並自動生成視覺化損益報表。

### 1.2 系統目標
*   **數據數位化**：取代紙本流水帳，實現營收與支出的數位化存檔。
*   **憑證雲端化**：支援上傳收據照片，解決紙本憑證難以保存與對帳的痛點。
*   **利潤可視化**：自動計算月度損益與損益平衡點，並以圖表呈現成本結構。
*   **預警機制**：針對即將到來的固定支出（如房租、稅金）提供提醒功能。
*   **極簡化操作**：優化手機瀏覽器體驗，確保老闆能隨時隨地快速輸入數據。

### 1.3 技術選型
*   **程式語言**：Python 3.9+
*   **Web UI 框架**：**Streamlit** (優點：無需編寫 HTML/CSS/JS 即可產出美觀的資料應用介面)
*   **資料處理**：Pandas (用於報表計算與圖表數據轉換)
*   **資料庫**：**SQLite** (單一檔案資料庫，無需額外安裝資料庫伺服器)
*   **資料庫 ORM**：**SQLAlchemy** (用於簡化資料庫操作與資料模型定義)
*   **圖表庫**：Streamlit 內建圖表 與 Plotly (用於更精確的財務圖表)

---

## 2. 系統架構與運作流程

### 2.1 整體架構
本系統採用單機單層架構，適合本地運行與快速驗證：

```
[使用者瀏覽器] <--> [Streamlit Web UI] <--> [Python 業務邏輯服務 (CRUD)] <--> [SQLAlchemy ORM] <--> [SQLite 資料庫檔案 (.db)]
                                          |
                                          +--> [本地資料夾 /uploads] (存儲收據照片)
```

### 2.2 運作流程詳解
1.  **資料輸入**：用戶透過 Streamlit 介面輸入營收或支出數據，若有收據則上傳照片。
2.  **資料處理**：Python 核心邏輯接收輸入，透過 SQLAlchemy 將數據寫入 `cafefinance.db`。若有檔案上傳，則將檔案保存至本地 `uploads/` 並在資料庫記錄路徑。
3.  **數據分析**：當用戶切換至「儀表板」時，系統調用 Pandas 讀取 SQLite 中的所有交易紀錄，進行月度加總、類別佔比計算。
4.  **視覺化呈現**：計算結果透過 Streamlit 渲染成圓餅圖、折線圖與提醒文字，呈現給用戶。

---

## 3. 核心模組設計

### 3.1 帳務模組 (`finance_service.py`)
*   **職責**：處理營收與支出的 CRUD (增刪查改) 操作。
*   **核心功能**：
    *   `add_sale()`: 紀錄每日營收與支付方式佔比。
    *   `add_expense()`: 紀錄支出金額、類別與存儲憑證路徑。
    *   `get_monthly_summary()`: 計算特定月份的總收入、總支出與淨利。

### 3.2 人事模組 (`labor_service.py`)
*   **職責**：管理員工工時與薪資計算。
*   **核心功能**：
    *   `calculate_payroll()`: 根據時薪與總工時自動計算月薪。
    *   `get_unpaid_salaries()`: 列出尚未標記為「已支付」的員工薪資。

### 3.3 提醒與通知模組 (`reminder_service.py`)
*   **職責**：掃描固定支出與稅務申報日。
*   **核心功能**：
    *   `check_upcoming_payments()`: 檢查未來 7 天內是否有房租、水電或稅金需要繳納。
    *   `get_tax_provision()`: 根據營收預算 5% 的營業稅額。

### 3.4 UI 介面模組 (`app.py`)
*   **職責**：定義 Streamlit 的多頁面導覽與視覺化組件。
*   **核心功能**：渲染側邊導覽欄、銷售輸入表單、財務圖表、供應商列表。

---

## 4. 資料庫設計

### 4.1 資料庫選型
選用 **SQLite**。原因在於其零配置、免安裝且為單一檔案，極度適合 MVP 階段與 AI 輔助開發，遷移與備份僅需複製檔案。

### 4.2 資料表設計

#### Table: `sales` (營收紀錄)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 唯一識別碼 | 主鍵，自動遞增 |
| date | DATE | 營收日期 | |
| amount | FLOAT | 總營收金額 | |
| cash_amount | FLOAT | 現金收入 | |
| digital_amount| FLOAT | 行動支付/信用卡收入 | |
| category | STRING | 銷售類別 | 如：飲品、咖啡豆、甜點 |

#### Table: `expenses` (支出紀錄)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 唯一識別碼 | 主鍵 |
| date | DATE | 支出日期 | |
| amount | FLOAT | 支出金額 | |
| category | STRING | 支出類別 | 進貨、租金、水電、雜項 |
| supplier_id | INTEGER | 供應商 ID | 外鍵關聯 suppliers |
| receipt_path | STRING | 憑證照片路徑 | 存儲本地檔案位址 |
| is_recurring | BOOLEAN | 是否為固定支出 | 如租金、訂閱費 |

#### Table: `employees` (員工管理)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 唯一識別碼 | 主鍵 |
| name | STRING | 姓名 | |
| hourly_rate | FLOAT | 時薪 | 正職可填 0，改用月薪欄位 |
| base_salary | FLOAT | 月薪底薪 | |

#### Table: `suppliers` (供應商通訊錄)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 唯一識別碼 | 主鍵 |
| name | STRING | 廠商名稱 | |
| contact_person| STRING | 聯絡人 | |
| phone | STRING | 電話 | |
| item_type | STRING | 供應項目 | 如：鮮乳、咖啡生豆 |

---

## 5. 使用者介面與互動規劃

### 5.1 頁面結構
*   **🏠 財務儀表板 (Dashboard)**：
    *   上方顯示本月總利潤、今日營收。
    *   中間顯示「損益平衡進度條」。
    *   下方顯示成本佔比圓餅圖 (進貨 vs 人事 vs 租金)。
*   **💰 營收與支出錄入**：
    *   切換式表單：一鍵切換新增「營收」或「支出」。
    *   支援相機調用或檔案選取器上傳收據。
*   **👥 人事與工時**：
    *   員工清單與本月應付薪資試算。
*   **📒 供應商管理**：
    *   快速撥號與過往進貨紀錄搜尋。

### 5.2 核心互動流程
1.  **紀錄支出**：老闆點擊「新增支出」-> 輸入 5000 元 -> 選擇類別「進貨」-> 點擊照片按鈕拍攝收據 -> 提交。
2.  **查看警示**：儀表板首頁以紅色高亮顯示「距離房租繳納還有 3 天」。
3.  **決策分析**：老闆查看「損益平衡圖」，發現目前進度 80%，決定下週舉辦促銷活動衝刺營收。

---

## 6. API 設計 / 功能函數

### 6.1 `database.py` (基礎架構)
*   `get_engine()`: 建立 SQLite 連線引擎。
*   `init_db()`: 建立所有資料表。

### 6.2 `finance_logic.py` (核心計算)
*   `calculate_be_point(fixed_costs, variable_cost_ratio)`
    *   **輸入**：固定成本、變動成本率。
    *   **輸出**：損益平衡營收目標。
*   `get_category_distribution(month)`
    *   **職責**：將支出按類別分組，回傳給圖表組件。

---

## 7. 錯誤處理策略

*   **資料格式錯誤**：
    *   **情境**：用戶在金額欄位輸入中文。
    *   **策略**：使用 Streamlit `number_input` 強制限制型別，並在提交前檢查數值是否大於 0。
*   **憑證遺失**：
    *   **情境**：資料庫有紀錄但 `uploads/` 資料夾中的圖片被手動刪除。
    *   **UI 呈現**：在檢視時顯示「預設占位圖」，並提示用戶「憑證檔案已失聯」。
*   **資料庫鎖定 (Database Locked)**：
    *   **情境**：多個視窗同時寫入 SQLite。
    *   **策略**：SQLAlchemy 內建連線池管理，並在 Streamlit 中使用 `@st.cache_resource` 確保連線單一化。

---

## 8. 實作路徑 (Implementation Roadmap)

### 8.1 環境建置與依賴安裝
```bash
mkdir cafe_finance_pro
cd cafe_finance_pro
python -m venv venv
# Windows: .\venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
```

**requirements.txt:**
```text
streamlit
pandas
sqlalchemy
plotly
pillow
```

**安裝指令：**
```bash
pip install -r requirements.txt
```

**.gitignore:**
```text
venv/
__pycache__/
*.db
uploads/
```

### 8.2 資料庫模組開發 (`database.py`)
1.  使用 `sqlalchemy.ext.declarative` 定義 `Base` 類別。
2.  依據第 4 節定義 `Sale`, `Expense`, `Employee`, `Supplier` 類別。
3.  實作 `save_upload_file(uploaded_file)` 函數，將上傳的收據存入 `uploads/` 目錄並回傳路徑。

### 8.3 核心業務邏輯開發 (`logic.py`)
1.  撰寫 `get_dashboard_data()` 函數：從資料庫讀取數據並用 Pandas 彙總。
2.  撰寫薪資計算邏輯，確保考慮到時薪與總工時的乘積。

### 8.4 使用者介面開發 (`app.py`)
1.  設定 `st.set_page_config` 為寬頁面模式。
2.  利用 `st.sidebar.selectbox` 製作導覽選單（儀表板、營收錄入、支出錄入、人事、設定）。
3.  **儀表板頁面**：使用 `st.metric` 顯示關鍵數字，`st.plotly_chart` 顯示圓餅圖。
4.  **表單頁面**：使用 `st.form` 整合所有輸入欄位，確保資料一次性提交。

### 8.5 測試與驗證
1.  **冒煙測試**：手動輸入一筆營收與一筆支出，檢查儀表板是否即時更新。
2.  **圖片測試**：上傳一張照片，檢查 `uploads/` 資料夾是否出現新檔案。
3.  **計算測試**：輸入已知數據（營收 100, 支出 60），確認利潤顯示為 40 且稅金預留為 5。

### 8.6 部署與運行說明
開發者或用戶僅需在終端機執行：
```bash
streamlit run app.py
```
系統將自動在瀏覽器打開 `http://localhost:8501`。

---
*本文件完結*