import os

from fastapi import FastAPI, WebSocket

from app.room_manager import rooms
from app.routers import admin, tasks, users
from app.schemas import HealthOut, RoomMembers
from app.ws import handle_room_socket

app = FastAPI(title="KR5 Tasks", version="1.0")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthOut)
def health_check() -> HealthOut:
    return HealthOut(status="ok", env=os.getenv("APP_ENV", "local"))


@app.get("/rooms/{room_id}/users", response_model=RoomMembers)
def room_members(room_id: str) -> RoomMembers:
    return RoomMembers(room_id=room_id, users=rooms.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def room_ws(room_id: str, websocket: WebSocket) -> None:
    await handle_room_socket(room_id, websocket)
