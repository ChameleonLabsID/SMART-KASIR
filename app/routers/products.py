from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, database, auth

router = APIRouter(
    prefix="/products",
    tags=["Products (Master Data)"]
)

# 1. AMBIL SEMUA PRODUK (GET)
@router.get("/", response_model=List[schemas.ProductResponse])
def get_products(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # Jika Super Admin, lihat semua (atau logic lain sesuai kebutuhan)
    # Jika Mitra, lihat produk yang ada di outlet dia (melalui Inventory)
    
    # Note: Logic ini agak tricky karena Product itu Master Data (Global), 
    # tapi Inventory itu Lokal per Outlet.
    # Untuk simplifikasi SaaS: Setiap Mitra bikin Produk = Produk itu milik dia.
    
    # Kita ambil data inventory outlet dia, lalu ambil detail produknya
    inventories = db.query(models.Inventory).filter(
        models.Inventory.outlet_id == current_user.outlet_id
    ).all()
    
    # Extract product details from inventory
    products = [inv.product for inv in inventories]
    return products

# 2. TAMBAH PRODUK BARU (POST)
@router.post("/", response_model=schemas.ProductResponse)
def create_product(
    product_data: schemas.ProductCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # Cek SKU biar gak duplikat
    if db.query(models.Product).filter(models.Product.sku == product_data.sku).first():
        raise HTTPException(status_code=400, detail="Kode SKU sudah terdaftar!")

    # 1. Buat Master Product
    new_product = models.Product(
        sku=product_data.sku,
        name=product_data.name,
        base_price=product_data.base_price,
        cost_price=product_data.cost_price,
        description=product_data.description,
        image_url=product_data.image_url
    )
    db.add(new_product)
    db.flush() # Biar dapat ID produknya

    # 2. Otomatis Masukkan ke Inventory Outlet si User
    # (Stok awal 0 dulu, nanti bisa diupdate lewat fitur stok)
    new_inventory = models.Inventory(
        outlet_id=current_user.outlet_id,
        product_id=new_product.id,
        quantity=0 
    )
    db.add(new_inventory)
    
    db.commit()
    db.refresh(new_product)
    return new_product

# 3. HAPUS PRODUK (DELETE)
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_admin_user) # Cuma Admin/Owner yg boleh
):
    # Hapus Inventory dulu (karena Foreign Key)
    db.query(models.Inventory).filter(
        models.Inventory.product_id == product_id,
        models.Inventory.outlet_id == current_user.outlet_id
    ).delete()

    # Hapus Produk Master (Hati-hati: Di real app biasanya cuma 'Soft Delete' / non-aktifkan)
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
    
    return {"message": "Produk berhasil dihapus"}