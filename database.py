import os
import shutil
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()
DB_URL = "sqlite:///cafefinance.db"
UPLOAD_DIR = "uploads"

# --- 資料庫模型定義 ---

class Sale(Base):
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    cash_amount = Column(Float, default=0.0)
    digital_amount = Column(Float, default=0.0)
    category = Column(String)  # 如：飲品、咖啡豆、甜點

class Expense(Base):
    __tablename__ = 'expenses'
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String)  # 進貨、租金、水電、雜項
    supplier_id = Column(Integer, ForeignKey('suppliers.id'))
    receipt_path = Column(String)  # 憑證照片路徑
    is_recurring = Column(Boolean, default=False)
    
    supplier = relationship("Supplier", back_populates="expenses")

class Employee(Base):
    __tablename__ = 'employees'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    hourly_rate = Column(Float, default=0.0)
    base_salary = Column(Float, default=0.0)

class Supplier(Base):
    __tablename__ = 'suppliers'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    contact_person = Column(String)
    phone = Column(String)
    item_type = Column(String)  # 如：鮮乳、咖啡生豆
    
    expenses = relationship("Expense", back_populates="supplier")

# --- 資料庫連線與輔助函數 ---

engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """初始化資料庫與資料表"""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    Base.metadata.create_all(bind=engine)

def get_db():
    """取得資料庫會話"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save_upload_file(uploaded_file):
    """將上傳的憑證存入 uploads/ 並回傳路徑"""
    if uploaded_file is not None:
        if not os.path.exists(UPLOAD_DIR):
            os.makedirs(UPLOAD_DIR)
        
        # 產生唯一檔名：timestamp_原始檔名
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}_{uploaded_file.name}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return file_path
    return None
