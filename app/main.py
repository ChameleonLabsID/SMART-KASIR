from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from . import models
from .database import engine
# UPDATE 1: Fix Typo (procurment -> procurement) dan pastikan file procurement.py sudah ada di folder routers
from .routers import transactions, websockets, auth_router, products, procurement
import os

# Create Database Tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Kasir API",
    swagger_ui_parameters={"persistAuthorization": True} 
)

# --- SETUP SECURITY (JWT LOCK ICON) ---
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Smart Kasir API",
        version="1.0.0",
        description="Sistem Kasir Terintegrasi (POS + Procurement)",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": "token",
                    "scopes": {}
                }
            }
        }
    }
    openapi_schema["security"] = [{"OAuth2PasswordBearer": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# --- MIDDLEWARE ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- UPDATE 2: REGISTER ROUTERS ---
app.include_router(auth_router.router)
app.include_router(products.router)
app.include_router(transactions.router)
app.include_router(websockets.router)
app.include_router(procurement.router) # <-- Modul Pengadaan Baru

# --- UPDATE 3: FRONTEND TEMPLATES CONFIG ---
# Mount folder static untuk CSS/JS/Images
# Pastikan kamu membuat folder kosong bernama "static" di root project
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup Jinja2 untuk membaca folder templates
templates = Jinja2Templates(directory="templates")

# --- FRONTEND ROUTES (PAGE NAVIGATION) ---

@app.get("/")
def read_root():
    # Redirect user ke halaman login saat pertama buka
    return RedirectResponse(url="/login")

@app.get("/login")
async def login_page(request: Request):
    # Pastikan file templates/login.html ada
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/admin/dashboard")
async def admin_dashboard(request: Request):
    # Pastikan file templates/admin/dashboard.html ada
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})

@app.get("/mitra/pos")
async def mitra_pos(request: Request):
    # Pastikan file templates/mitra/pos.html ada
    return templates.TemplateResponse("mitra/pos.html", {"request": request})