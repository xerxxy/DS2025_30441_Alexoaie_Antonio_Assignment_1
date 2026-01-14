from typing import Dict, List
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_user_connections: Dict[str, WebSocket] = {}
        self.active_admin_connections: Dict[str, WebSocket] = {}

    async def connect_user(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_user_connections[user_id] = websocket
        print(f"User connected: {user_id}")

    def disconnect_user(self, user_id: str):
        if user_id in self.active_user_connections:
            del self.active_user_connections[user_id]
            print(f"User disconnected: {user_id}")

    async def send_to_user(self, message: str, user_id: str):
        if user_id in self.active_user_connections:
            try:
                await self.active_user_connections[user_id].send_text(message)
            except Exception as e:
                print(f"Error sending to user {user_id}: {e}")

    async def connect_admin(self, websocket: WebSocket, admin_id: str):
        await websocket.accept()
        self.active_admin_connections[admin_id] = websocket
        print(f"Admin connected: {admin_id}")

    def disconnect_admin(self, admin_id: str):
        if admin_id in self.active_admin_connections:
            del self.active_admin_connections[admin_id]
            print(f"Admin disconnected: {admin_id}")

    async def broadcast_to_admins(self, message: str):
        """Sends a message to ALL connected admins"""
        for admin_id, connection in self.active_admin_connections.items():
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"Error broadcasting to admin {admin_id}: {e}")

manager = ConnectionManager()