# 🚀 SMART KASIR (Point of Sales System)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95%2B-009688?logo=fastapi&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-3.0-38B2AC?logo=tailwind-css&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

**Smart Kasir** adalah aplikasi Point of Sales (POS) modern berbasis web yang dirancang untuk manajemen ritel terpusat. Aplikasi ini menghubungkan **Kantor Pusat (Admin)** dengan **Mitra Cabang (Outlet)** secara real-time.

Dibangun dengan performa tinggi menggunakan **FastAPI** di backend dan antarmuka yang bersih menggunakan **Tailwind CSS**.

---

## 📸 Preview

*(Kamu bisa menambahkan screenshot dashboard di sini nanti)*

| Login Page | Admin Dashboard | Mitra POS |
| :---: | :---: | :---: |
| ![Login](https://via.placeholder.com/300x200?text=Login+Page) | ![Dashboard](https://via.placeholder.com/300x200?text=Admin+Dashboard) | ![POS](https://via.placeholder.com/300x200?text=Mitra+POS) |

---

## ✨ Fitur Unggulan

### 🏢 Untuk Super Admin (Pusat)
* **Dashboard Real-time:** Memantau total pendapatan dan transaksi via WebSockets.
* **Master Data Produk:** Mengelola katalog produk terpusat (Harga Jual & HPP).
* **Manajemen Mitra:** Mendaftarkan akun owner dan cabang baru.
* **Procurement Approval:** Menyetujui atau menolak permintaan stok dari mitra.
* **Audit Trail:** Log aktivitas lengkap untuk keamanan data.

### 🏪 Untuk Mitra (Outlet/Kasir)
* **Point of Sales (POS):** Antarmuka kasir yang cepat, responsif, dan mudah digunakan.
* **Manajemen Stok Lokal:** Melihat stok toko sendiri secara real-time.
* **Request Stok:** Fitur pengajuan permintaan barang ke pusat.
* **Metode Pembayaran:** Dukungan input Cash dan QRIS.
* **Cetak Struk:** Simulasi cetak struk belanja.

---

## 🛠️ Teknologi yang Digunakan

### Backend
* **[FastAPI](https://fastapi.tiangolo.com/):** Framework Python modern, super cepat, untuk membangun API.
* **[SQLAlchemy](https://www.sqlalchemy.org/):** ORM untuk interaksi database yang aman.
* **[SQLite](https://www.sqlite.org/):** Database ringan (bisa dimigrasi ke PostgreSQL/MySQL).
* **[Pydantic](https://docs.pydantic.dev/):** Validasi data yang ketat.
* **JWT (JSON Web Tokens):** Sistem autentikasi yang aman.
* **WebSockets:** Untuk notifikasi data real-time.

### Frontend
* **HTML5 & JavaScript (Vanilla):** Tanpa framework berat, menggunakan Fetch API.
* **[Tailwind CSS](https://tailwindcss.com/):** Utility-first CSS framework untuk desain modern.
* **[SweetAlert2](https://sweetalert2.github.io/):** Popup notifikasi yang cantik.
* **[Chart.js](https://www.chartjs.org/):** Visualisasi data grafik pendapatan.

---

## 📂 Struktur Proyek

```bash
SMART-KASIR/
├── app/
│   ├── routers/          # Endpoint API (Auth, Produk, Transaksi, dll)
│   ├── models.py         # Struktur Database (SQLAlchemy)
│   ├── schemas.py        # Validasi Data (Pydantic)
│   ├── database.py       # Koneksi Database
│   └── main.py           # Entry point aplikasi
├── templates/            # File Frontend (HTML)
│   ├── admin/            # Dashboard Admin
│   ├── mitra/            # POS Kasir
│   └── login.html
├── static/               # Asset statis (CSS/JS/Images)
├── requirements.txt      # Daftar dependensi Python
└── smartkasir.db         # File Database SQLite
