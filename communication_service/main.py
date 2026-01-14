import json
import threading
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from manager import manager
from chat_logic import chatbot
from listener import start_notification_listener

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    loop = asyncio.get_running_loop()
    
    t = threading.Thread(target=start_notification_listener, args=(loop,))
    t.daemon = True
    t.start()

@app.get("/")
def health_check():
    return {"status": "Communication Service is running"}

@app.websocket("/ws/chat/{user_id}")
async def client_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect_user(websocket, user_id)
    try:
        while True:
            raw_data = await websocket.receive_text()
            
            try:
                message_data = json.loads(raw_data)
                content = message_data.get("content", "")
                mode = message_data.get("mode", "AI")
            except json.JSONDecodeError:
                content = raw_data
                mode = "AI"

            admin_notification = json.dumps({
                "sender": user_id, 
                "content": content,
                "type": "CLIENT_MESSAGE",
                "mode": mode
            })
            await manager.broadcast_to_admins(admin_notification)

            if mode == "AI":
                bot_response = await chatbot.process_message(content)
                await manager.send_to_user(f"Bot: {bot_response}", user_id)
                
                await manager.broadcast_to_admins(json.dumps({
                    "sender": "Bot",
                    "target": user_id,
                    "content": bot_response,
                    "type": "BOT_RESPONSE"
                }))
            
            elif mode == "ADMIN":
                pass

    except WebSocketDisconnect:
        manager.disconnect_user(user_id)
        await manager.broadcast_to_admins(json.dumps({
            "type": "SYSTEM", 
            "content": f"User {user_id} disconnected"
        }))


@app.websocket("/ws/admin/{admin_id}")
async def admin_endpoint(websocket: WebSocket, admin_id: str):
    await manager.connect_admin(websocket, admin_id)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                message_data = json.loads(data)
                target_user = message_data.get("target_user")
                content = message_data.get("message")
                
                if target_user and content:
                    await manager.send_to_user(f"Admin: {content}", target_user)
            except json.JSONDecodeError:
                pass

    except WebSocketDisconnect:
        manager.disconnect_admin(admin_id)