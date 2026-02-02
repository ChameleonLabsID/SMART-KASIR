from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..websocket_manager import manager

router = APIRouter()

@router.websocket("/ws/admin-dashboard")
async def websocket_endpoint(websocket: WebSocket):
    """
    Frontend React nanti akan connect ke URL ini:
    ws://localhost:8000/ws/admin-dashboard
    """
    await manager.connect(websocket)
    try:
        while True:
            # Server 'mendengarkan' kalau-kalau Admin kirim pesan (misal: Ping)
            # Biar koneksi tidak putus (Keep-Alive)
            data = await websocket.receive_text()
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)