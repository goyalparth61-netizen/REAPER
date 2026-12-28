import asyncio
import time
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List

from app.workflows.repair_orchestrator import register_stage_listener
from app.core.logging import logger
from app.core.security import decode_token
from app.core.config import settings
from app.repositories.user_repo import UserRepository
from app.database.session import SessionLocal
from app.repositories.repair_repo import RepairRepository

router = APIRouter(prefix="/ws", tags=["Real-time"])

# Connected client manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.loop = None

    async def connect(self, repair_id: str, websocket: WebSocket):
        self.loop = asyncio.get_running_loop()
        await websocket.accept(subprotocol="reaper" if "reaper" in websocket.scope.get("subprotocols", []) else None)
        if repair_id not in self.active_connections:
            self.active_connections[repair_id] = []
        self.active_connections[repair_id].append(websocket)

    def disconnect(self, repair_id: str, websocket: WebSocket):
        if repair_id in self.active_connections:
            if websocket in self.active_connections[repair_id]:
                self.active_connections[repair_id].remove(websocket)
            if not self.active_connections[repair_id]:
                del self.active_connections[repair_id]
        if not self.active_connections:
            self.loop = None

    async def broadcast_to_repair(self, repair_id: str, message: dict):
        if repair_id in self.active_connections:
            for connection in list(self.active_connections[repair_id]):
                try:
                    await connection.send_text(json.dumps(message))
                except Exception:
                    self.disconnect(repair_id, connection)


manager = ConnectionManager()

# Hook orchestrator stage notifications into WebSocket broadcast
def on_stage_event(event: dict):
    repair_id = event.get("repair_id")
    if repair_id:
        loop = manager.loop
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(manager.broadcast_to_repair(repair_id, event), loop)


register_stage_listener(on_stage_event)


@router.websocket("/repairs/{repair_id}")
async def repair_websocket_endpoint(websocket: WebSocket, repair_id: str):
    origin = websocket.headers.get("origin")
    if origin and origin not in settings.CORS_ORIGINS:
        await websocket.close(code=4403)
        return
    authorization = websocket.headers.get("authorization", "")
    offered = websocket.scope.get("subprotocols", [])
    # Browser clients can offer ["reaper", "bearer.<JWT>"]; the server
    # selects only the fixed protocol and does not echo the token.
    token = authorization.removeprefix("Bearer ") if authorization.startswith("Bearer ") else next(
        (item.removeprefix("bearer.") for item in offered if item.startswith("bearer.")), ""
    )
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=4401)
        return
    db = SessionLocal()
    try:
        user = UserRepository(db).get_by_id(payload["user_id"])
        if not user or not user.is_active or not user.is_verified or payload.get("sub") != user.email:
            await websocket.close(code=4401)
            return
        repair = RepairRepository(db).get_by_id(repair_id, user_id=user.id)
        if not repair:
            await websocket.close(code=4404)
            return
    finally:
        db.close()
    await manager.connect(repair_id, websocket)
    try:
        # Send initial confirmation
        await websocket.send_text(json.dumps({
            "type": "SUBSCRIBED",
            "repair_id": repair_id,
            "message": f"Subscribed to live execution telemetry for {repair_id}."
        }))
        while True:
            # Keep socket alive
            remaining = payload["exp"] - time.time()
            if remaining <= 0:
                await websocket.close(code=4401)
                break
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=remaining)
            except asyncio.TimeoutError:
                await websocket.close(code=4401)
                break
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        manager.disconnect(repair_id, websocket)
    except Exception as e:
        logger.warning("Telemetry websocket closed (%s)", type(e).__name__)
    finally:
        manager.disconnect(repair_id, websocket)
