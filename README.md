# 🚀 SMART KASIR (Point of Sales System)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95%2B-009688?logo=fastapi&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-3.0-38B2AC?logo=tailwind-css&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

**Smart Kasir** adalah aplikasi Point of Sales (POS) modern berbasis web yang dirancang untuk manajemen ritel terpusat. Aplikasi ini menghubungkan **Kantor Pusat (Admin)** dengan **Mitra Cabang (Outlet)** secara real-time.

---

## 📸 Preview

| Halaman Login | Dashboard Admin | Kasir (POS) |
| :---: | :---: | :---: |
| ![Login Page](https://via.placeholder.com/300x200?text=Login+Screen) | ![Admin Dashboard](https://via.placeholder.com/300x200?text=Admin+Dashboard) | ![POS Interface](https://via.placeholder.com/300x200?text=Mitra+POS) |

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

## 🛠️ Teknologi

* **Backend:** FastAPI, SQLAlchemy, Pydantic, JWT.
* **Database:** SQLite (Default) / PostgreSQL (Ready).
* **Frontend:** HTML5, Tailwind CSS, JavaScript (Vanilla), SweetAlert2, Chart.js.

---

## 💻 Panduan Instalasi (Cara Menjalankan)

Ikuti langkah-langkah berikut untuk menjalankan aplikasi di komputer lokal kamu:

### 1️⃣ Clone Repository
Unduh kode sumber ke komputermu:
```bash
git clone [https://github.com/ChameleonLabsID/SMART-KASIR.git](https://github.com/ChameleonLabsID/SMART-KASIR.git)
cd SMART-KASIR
