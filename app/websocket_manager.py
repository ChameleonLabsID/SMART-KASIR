from fastapi import WebSocket
from typing import List
import json

class ConnectionManager:
    """
    Manajer koneksi Real-time.
    Tugasnya: Menyimpan siapa saja Admin yang sedang online,
    dan mengirim data ke mereka.
    """
    def __init__(self):
        # List untuk menyimpan semua admin yang sedang membuka Dashboard
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"📡 Admin Connected. Total Active: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"📴 Admin Disconnected. Total Active: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """
        Kirim pesan ke SEMUA admin yang sedang online.
        """
        # Kita ubah dict jadi JSON string biar bisa dikirim lewat jaringan
        payload = json.dumps(message, default=str) 
        
        for connection in self.active_connections:
            try:
                await connection.send_text(payload)
            except Exception as e:
                # Kadang koneksi putus tapi belum terdeteksi disconnect
                print(f"Error sending message: {e}")

# Inisialisasi Instance (Singleton)
# Kita pakai variabel 'manager' ini di seluruh aplikasi nanti
manager = ConnectionManager()