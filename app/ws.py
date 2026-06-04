from fastapi import WebSocket, WebSocketDisconnect

from app.room_manager import rooms

MAX_TEXT = 300


async def handle_room_socket(room_id: str, websocket: WebSocket) -> None:
    raw_name = websocket.query_params.get("username")
    if raw_name is None or not raw_name.strip():
        await websocket.close(code=1008)
        return

    username = raw_name.strip()
    await websocket.accept()
    rooms.connect(room_id, username, websocket)

    await rooms.broadcast(
        room_id,
        {"type": "join", "room_id": room_id, "username": username},
    )

    try:
        while True:
            packet = await websocket.receive_json()
            if packet.get("type") != "message":
                continue

            text = packet.get("text", "")
            if len(text) > MAX_TEXT:
                await websocket.send_json(
                    {"type": "error", "detail": "Message is too long"}
                )
                continue

            await rooms.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        rooms.disconnect(room_id, username, websocket)
