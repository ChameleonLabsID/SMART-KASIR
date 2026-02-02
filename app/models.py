from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, DECIMAL, Enum, Text
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from .database import Base
import enum
import uuid
import datetime

# Base class untuk semua model
Base = declarative_base()

# --- ENUMS (Pilihan Terbatas untuk Data yang Konsisten) ---
class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"  # Pemilik sistem pusat
    MITRA_OWNER = "mitra_owner"  # Pemilik cabang
    CASHIER = "cashier"          # Kasir (hanya input transaksi)

class MutationType(str, enum.Enum):
    IN = "in"               # Barang masuk (Restock)
    OUT = "out"             # Barang keluar (Penjualan)
    ADJUSTMENT = "adj"      # Penyesuaian (Stok opname/Barang hilang)
    
class RequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"

class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    QRIS = "qris"
    TRANSFER = "transfer"

# --- CORE TABLES ---

class Outlet(Base):
    __tablename__ = "outlets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # Misal: "Cabang Malioboro"
    address = Column(Text, nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relasi: Satu outlet punya banyak user, inventory, dan transaksi
    users = relationship("User", back_populates="outlet")
    inventories = relationship("Inventory", back_populates="outlet")
    transactions = relationship("Transaction", back_populates="outlet")
    stock_requests = relationship("StockRequest", back_populates="outlet")
    
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.CASHIER)
    is_active = Column(Boolean, default=True)
    
    # Outlet ID bisa NULL jika dia adalah Super Admin (Pusat)
    outlet_id = Column(Integer, ForeignKey("outlets.id"), nullable=True)
    
    outlet = relationship("Outlet", back_populates="users")
    transactions = relationship("Transaction", back_populates="cashier")
    logs = relationship("ActivityLog", back_populates="user")

class Product(Base):
    """
    Master Produk. Harga di sini adalah harga acuan saat ini.
    Mitra TIDAK BISA ubah ini.
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, index=True, nullable=False) # Barcode
    name = Column(String(100), index=True, nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String(255), nullable=True)
    
    # Harga Jual (Base Price) & HPP (Cost Price)
    base_price = Column(DECIMAL(10, 2), nullable=False) 
    cost_price = Column(DECIMAL(10, 2), nullable=False) # Rahasia dapur (Admin Only)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    inventories = relationship("Inventory", back_populates="product")

# --- INVENTORY & LOGISTICS ---

class Inventory(Base):
    """
    Stok spesifik per outlet. 
    Product A di Outlet 1 bisa sisa 5, di Outlet 2 sisa 100.
    """
    __tablename__ = "inventories"

    id = Column(Integer, primary_key=True, index=True)
    outlet_id = Column(Integer, ForeignKey("outlets.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    quantity = Column(Integer, default=0, nullable=False)
    low_stock_threshold = Column(Integer, default=10) # Alert jika stok < 10
    
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

    outlet = relationship("Outlet", back_populates="inventories")
    product = relationship("Product", back_populates="inventories")
    mutations = relationship("StockMutation", back_populates="inventory")

class StockMutation(Base):
    """
    AUDIT TRAIL: Mencatat setiap pergerakan barang.
    Anti-maling & Anti-bingung kenapa stok tiba-tiba habis.
    """
    __tablename__ = "stock_mutations"
    id = Column(Integer, primary_key=True, index=True)
    inventory_id = Column(Integer, ForeignKey("inventories.id"), nullable=False)
    mutation_type = Column(Enum(MutationType), nullable=False)
    qty_change = Column(Integer, nullable=False) # Contoh: +50 atau -1
    reason = Column(String(255), nullable=True) # "Stok Awal", "Penjualan TRX-001", "Barang Rusak"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    inventory = relationship("Inventory", back_populates="mutations")
    
# --- TRANSACTIONS (POS) ---

class Transaction(Base):
    __tablename__ = "transactions"

    # UUID agar ID transaksi terlihat unik & susah ditebak kompetitor (cth: a0eebc99-9c0b...)
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    outlet_id = Column(Integer, ForeignKey("outlets.id"), nullable=False)
    cashier_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    total_amount = Column(DECIMAL(12, 2), nullable=False)
    payment_method = Column(Enum(PaymentMethod), default=PaymentMethod.CASH)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True) # Indexing penting untuk filter tanggal di Dashboard!

    outlet = relationship("Outlet", back_populates="transactions")
    cashier = relationship("User", back_populates="transactions")
    items = relationship("TransactionItem", back_populates="transaction")

class TransactionItem(Base):
    __tablename__ = "transaction_items"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(36), ForeignKey("transactions.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    quantity = Column(Integer, nullable=False)
    
    # SNAPSHOT HARGA: Penting! Harga disimpan saat transaksi terjadi.
    # Jika besok harga di Master Product naik, laporan keuangan hari ini tidak boleh berubah.
    price_snapshot = Column(DECIMAL(10, 2), nullable=False) 
    cost_price_snapshot = Column(DECIMAL(10, 2), nullable=False) # Untuk hitung profit per transaksi

    transaction = relationship("Transaction", back_populates="items")
    product = relationship("Product")

# --- NEW: FITUR PENGADAAN (PROCUREMENT) ---
class StockRequest(Base):
    __tablename__ = "stock_requests"
    id = Column(Integer, primary_key=True, index=True)
    outlet_id = Column(Integer, ForeignKey("outlets.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity_requested = Column(Integer, nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    outlet = relationship("Outlet", back_populates="stock_requests")
    product = relationship("Product")

# --- NEW: LOG AKTIVITAS (AUDIT TRAIL) ---
class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(50), nullable=False) # CONTOH: "LOGIN", "UPDATE_PRICE"
    details = Column(Text, nullable=True) # JSON String atau deskripsi
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="logs")        