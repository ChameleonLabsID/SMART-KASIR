from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from .. import database, models, schemas, auth

router = APIRouter(tags=["Authentication"])

# Endpoint untuk Login & Dapat Token
@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(database.get_db)
):
    # 1. Cari user di DB berdasarkan email
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    
    # 2. Cek password
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau Password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Kalau sukses, bikin Token
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email, "role": user.role}, # Data yang disimpan dalam token
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# Endpoint Rahasia: Buat Akun Pertama (Initial Seeding)
# Nanti endpoint ini harus dihapus kalau sudah production!
@router.post("/setup-initial-admin")
def create_super_admin(db: Session = Depends(database.get_db)):
    # Cek apakah sudah ada user?
    if db.query(models.User).count() > 0:
        return {"message": "Admin sudah ada. Tidak bisa buat lagi lewat jalur ini."}
    
    hashed_password = auth.get_password_hash("admin123") # Password default
    
    new_admin = models.User(
        email="admin@smartkasir.id",
        password_hash=hashed_password,
        full_name="Super Administrator",
        # TAMBAHKAN .value DI SINI BIAR JADI STRING "super_admin"
        role=models.UserRole.SUPER_ADMIN.value, 
        is_active=True
    )
    db.add(new_admin)
    db.commit()
    return {"message": "Super Admin berhasil dibuat! Email: admin@smartkasir.id, Pass: admin123"}