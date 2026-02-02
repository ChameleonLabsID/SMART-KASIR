from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from . import models, schemas, database

# --- KONFIGURASI KEAMANAN ---
# Di dunia nyata, SECRET_KEY ini harus panjang dan rahasia! Simpan di .env
SECRET_KEY = "kunci_rahasia_super_smart_kasir_jangan_disebar"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # Token berlaku 24 jam

# Setup Hashing Password
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Setup Skema Login (Token diambil dari URL /token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- FUNGSI BANTUAN (TOOLS) ---

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# --- DEPENDENCY: CEK USER LOGIN ---
# Fungsi ini akan dipasang di setiap Router yang butuh login
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kredensial tidak valid (Token salah/expired)",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub") # 'sub' isinya email user
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception
        
    return user

# Cek apakah user aktif
async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Cek apakah user adalah SUPER ADMIN
async def get_admin_user(current_user: models.User = Depends(get_current_active_user)):
    if current_user.role != models.UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=403, 
            detail="Anda bukan Admin! Dilarang masuk area ini."
        )
    return current_user