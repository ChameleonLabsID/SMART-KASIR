from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, database, auth

router = APIRouter(
    prefix="/procurement",
    tags=["Procurement (Stock Requests)"]
)

# 1. MITRA: BUAT REQUEST STOK (POST)
@router.post("/request", response_model=schemas.StockRequestResponse)
def create_stock_request(
    request: schemas.StockRequestCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # Validasi: Hanya Mitra/Kasir yang butuh request. Admin tinggal input manual.
    if not current_user.outlet_id:
        raise HTTPException(status_code=400, detail="Super Admin tidak perlu request stok.")

    new_request = models.StockRequest(
        outlet_id=current_user.outlet_id,
        product_id=request.product_id,
        quantity_requested=request.quantity,
        status=models.RequestStatus.PENDING
    )
    
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request

# 2. ADMIN & MITRA: LIHAT DAFTAR REQUEST (GET)
@router.get("/", response_model=List[schemas.StockRequestResponse])
def get_stock_requests(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    query = db.query(models.StockRequest)
    
    # Jika Mitra: Cuma lihat request tokonya sendiri
    if current_user.role != models.UserRole.SUPER_ADMIN:
        query = query.filter(models.StockRequest.outlet_id == current_user.outlet_id)
        
    return query.order_by(models.StockRequest.created_at.desc()).all()

# 3. ADMIN: PROSES REQUEST (APPROVE/REJECT)
@router.post("/{request_id}/process")
def process_stock_request(
    request_id: int,
    action: str, # "approve" atau "reject"
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_admin_user) # Wajib Admin
):
    # Cari Request-nya
    stock_req = db.query(models.StockRequest).filter(models.StockRequest.id == request_id).first()
    if not stock_req:
        raise HTTPException(status_code=404, detail="Request tidak ditemukan")
        
    if stock_req.status != models.RequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Request ini sudah diproses sebelumnya.")

    if action == "reject":
        stock_req.status = models.RequestStatus.REJECTED
        db.commit()
        return {"message": "Request ditolak."}
    
    elif action == "approve":
        # --- CORE LOGIC: PINDAHKAN BARANG ---
        try:
            # 1. Cari Inventory Mitra (Ada gak barang ini di toko dia?)
            inventory = db.query(models.Inventory).filter(
                models.Inventory.outlet_id == stock_req.outlet_id,
                models.Inventory.product_id == stock_req.product_id
            ).first()
            
            # 2. Kalau belum ada, buat baru
            if not inventory:
                inventory = models.Inventory(
                    outlet_id=stock_req.outlet_id,
                    product_id=stock_req.product_id,
                    quantity=0
                )
                db.add(inventory)
                db.flush() # Biar dapat ID inventory baru

            # 3. Tambah Stok
            inventory.quantity += stock_req.quantity_requested
            
            # 4. Catat Mutasi (Audit Trail)
            mutation = models.StockMutation(
                inventory_id=inventory.id,
                mutation_type=models.MutationType.IN,
                qty_change=stock_req.quantity_requested,
                reason=f"Restock Request #{stock_req.id}",
                actor_id=current_user.id
            )
            db.add(mutation)
            
            # 5. Update Status Request
            stock_req.status = models.RequestStatus.COMPLETED
            
            db.commit()
            return {"message": f"Stok berhasil ditambahkan ke Outlet ID {stock_req.outlet_id}"}
            
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    else:
        raise HTTPException(status_code=400, detail="Action harus 'approve' atau 'reject'")