from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
import uuid

from .. import models, schemas, database, auth
from ..websocket_manager import manager 

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions (POS)"]
)

# Ganti menjadi ASYNC def agar bisa await websocket
@router.post("/", response_model=schemas.TransactionResponse)
async def create_transaction(
    transaction_data: schemas.TransactionCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # 1. Validasi Outlet
    if not current_user.outlet_id:
        raise HTTPException(status_code=400, detail="User ini tidak terdaftar di outlet manapun.")

    # --- OPTIMASI 1: AMBIL SEMUA STOK SEKALIGUS (Batch Fetching) ---
    # Daripada loop satu-satu cari stok ke DB, kita ambil semua yang dibutuhkan dalam 1 query.
    requested_product_ids = [item.product_id for item in transaction_data.items]
    
    # Kita pakai 'joinedload' untuk langsung menarik data Product (Master Data)
    # supaya tidak perlu query lagi saat mau ambil harga.
    inventories = db.query(models.Inventory).options(joinedload(models.Inventory.product)).filter(
        models.Inventory.outlet_id == current_user.outlet_id,
        models.Inventory.product_id.in_(requested_product_ids)
    ).all()

    # Ubah list inventory jadi Dictionary biar pencariannya instan (O(1))
    inventory_map = {inv.product_id: inv for inv in inventories}

    total_transaction_amount = 0
    new_transaction_items = []
    new_mutations = []
    transaction_uid = str(uuid.uuid4())

    # 2. Logic Loop (Sekarang murni logic Python, tidak ada query DB di dalam loop)
    for item_req in transaction_data.items:
        inventory = inventory_map.get(item_req.product_id)

        # Validasi: Produk ada di toko gak?
        if not inventory:
            raise HTTPException(status_code=404, detail=f"Produk ID {item_req.product_id} tidak ditemukan di outlet ini.")
        
        # Validasi: Stok cukup gak?
        if inventory.quantity < item_req.quantity:
            raise HTTPException(
                status_code=400, 
                detail=f"Stok kurang untuk {inventory.product.name}. Sisa: {inventory.quantity}"
            )

        # Ambil data harga dari object yang sudah di-load (Tanpa Query DB lagi!)
        product_master = inventory.product
        item_price = product_master.base_price
        item_cost = product_master.cost_price

        # Update Stok di Memory (belum commit)
        inventory.quantity -= item_req.quantity

        # Siapkan Object Mutasi (Tanpa save dulu)
        new_mutations.append(models.StockMutation(
            inventory_id=inventory.id,
            mutation_type=models.MutationType.OUT,
            qty_change=-item_req.quantity,
            reason=f"Sales #{transaction_uid[:8]}",
            actor_id=current_user.id
        ))

        # Hitung Duit
        subtotal = item_price * item_req.quantity
        total_transaction_amount += subtotal

        # Siapkan Object Item Transaksi
        new_transaction_items.append(models.TransactionItem(
            transaction_id=transaction_uid,
            product_id=item_req.product_id,
            quantity=item_req.quantity,
            price_snapshot=item_price,
            cost_price_snapshot=item_cost
        ))

    # 3. Header Transaksi
    new_transaction = models.Transaction(
        id=transaction_uid,
        outlet_id=current_user.outlet_id,
        cashier_id=current_user.id,
        total_amount=total_transaction_amount,
        payment_method=transaction_data.payment_method
    )

    # --- OPTIMASI 2: ATOMIC TRANSACTION & BULK SAVE ---
    try:
        db.add(new_transaction)
        
        # add_all lebih efisien daripada loop db.add() satu-satu
        db.add_all(new_transaction_items)
        db.add_all(new_mutations)
        
        # Catat Log Aktivitas
        log = models.ActivityLog(
            user_id=current_user.id,
            action="TRANSACTION",
            details=f"Create Trans ID: {transaction_uid} Total: {total_transaction_amount}"
        )
        db.add(log)
        
        # SATU KALI COMMIT UNTUK SEMUANYA
        # Jika ada error sekecil apapun di atas, tidak ada data yang tersimpan (Aman!)
        db.commit()
        db.refresh(new_transaction)
        
        # 4. Kirim Notifikasi Real-time
        dashboard_payload = {
            "event": "new_transaction",
            "outlet_id": current_user.outlet_id,
            "total_amount": float(new_transaction.total_amount),
            "cashier": current_user.full_name,
            "timestamp": str(new_transaction.created_at)
        }
        await manager.broadcast(dashboard_payload)
        
        return new_transaction

    except Exception as e:
        db.rollback() # Batalkan semua perubahan jika error
        print(f"Error Transaction: {e}") # Log error di terminal server
        raise HTTPException(status_code=500, detail="Terjadi kesalahan sistem saat memproses transaksi.")
    
# TAMBAHKAN INI DI BAGIAN BAWAH:
@router.get("/", response_model=List[schemas.TransactionResponse])
def get_transactions(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    Fitur Dashboard: Mengambil daftar transaksi.
    - Jika Super Admin: Bisa lihat SEMUA transaksi.
    - Jika Mitra: HANYA lihat transaksi tokonya sendiri.
    """
    query = db.query(models.Transaction)
    
    # Filter Logic
    if current_user.role != "super_admin":
        # Mitra cuma boleh lihat datanya sendiri
        query = query.filter(models.Transaction.outlet_id == current_user.outlet_id)
    
    transactions = query.order_by(models.Transaction.created_at.desc()).offset(skip).limit(limit).all()
    return transactions    