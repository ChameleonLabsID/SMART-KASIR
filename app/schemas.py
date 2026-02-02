from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import List, Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal
from app.models import UserRole, PaymentMethod, MutationType

# --- 1. SHARED & BASE SCHEMAS ---
# ConfigDict ini agar Pydantic bisa membaca data langsung dari Object SQLAlchemy (ORM)
class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole = UserRole.CASHIER
    is_active: bool = True

class UserCreate(UserBase):
    password: str = Field(..., min_length=6) # Validasi password min 6 karakter
    outlet_id: Optional[int] = None # Super Admin tidak punya outlet

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase, ORMBase):
    id: int
    outlet_id: Optional[int] = None
    # PENTING: Password tidak kita return di sini demi keamanan!

class Token(BaseModel):
    access_token: str
    token_type: str

# --- 3. OUTLET SCHEMAS ---

class OutletBase(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None

class OutletCreate(OutletBase):
    pass

class OutletResponse(OutletBase, ORMBase):
    id: int
    created_at: datetime

# --- 4. PRODUCT SCHEMAS (MASTER DATA) ---

class ProductBase(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    category: Optional[str] = None

class ProductCreate(ProductBase):
    # Field(..., gt=0) memastikan angka harus lebih besar dari 0
    base_price: Decimal = Field(..., gt=0) 
    cost_price: Decimal = Field(..., gt=0) 

class ProductResponse(ProductBase, ORMBase):
    id: int
    base_price: Decimal
    # Note: cost_price (HPP) TIDAK dikirim ke response standar 
    # agar kasir/mitra tidak tahu modal kita.

class ProductResponseAdmin(ProductResponse):
    # Khusus Admin Pusat, boleh lihat modal
    cost_price: Decimal

# --- 5. INVENTORY & STOCK SCHEMAS ---

class InventoryResponse(ORMBase):
    id: int
    product_id: int
    product_name: str # Nanti kita inject dari relasi
    quantity: int
    low_stock_threshold: int

class StockMutationCreate(BaseModel):
    product_id: int
    qty_change: int # Bisa minus (keluar) atau plus (masuk)
    reason: str
    mutation_type: MutationType

# --- 6. TRANSACTION SCHEMAS (POS - Point of Sales) ---

# Item yang dikirim dari Frontend saat kasir input belanjaan
class TransactionItemRequest(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)

# Detail item untuk response (struk belanja)
class TransactionItemResponse(ORMBase):
    product_id: int
    product_name: str # Diambil dari relasi product.name
    quantity: int
    price_snapshot: Decimal
    subtotal: Decimal # Nanti dihitung (qty * price)

# Payload utama saat tombol "BAYAR" ditekan
class TransactionCreate(BaseModel):
    payment_method: PaymentMethod
    items: List[TransactionItemRequest]
    # Note: Kita TIDAK minta 'total_price' dari frontend.
    # Backend yang harus hitung ulang biar tidak dicurangi hacker/user iseng.

# Response lengkap untuk Struk / Dashboard
class TransactionResponse(ORMBase):
    id: UUID
    outlet_id: int
    cashier_name: str # Diambil dari relasi user.full_name
    total_amount: Decimal
    payment_method: PaymentMethod
    created_at: datetime
    items: List[TransactionItemResponse]

# --- 7. PROCUREMENT (STOCK REQUEST) SCHEMAS ---
class StockRequestCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)

class StockRequestResponse(ORMBase):
    id: int
    product_id: int
    quantity_requested: int
    status: str
    created_at: datetime

# --- 8. ACTIVITY LOG SCHEMAS ---
class ActivityLogResponse(ORMBase):
    id: int
    user_id: Optional[int]
    action: str
    details: Optional[str]
    created_at: datetime    