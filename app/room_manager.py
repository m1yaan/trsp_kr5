from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, dict[str, WebSocket]] = {}

    def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        self._rooms.setdefault(room_id, {})[username] = websocket

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        if room.get(username) is websocket:
            room.pop(username, None)
        if not room:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self._rooms.get(room_id, {})
        stale: list[str] = []
        for name, ws in room.items():
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(name)
        for name in stale:
            room.pop(name, None)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self._rooms.get(room_id, {}).keys())

    def reset(self) -> None:
        self._rooms.clear()


rooms = RoomManager()
