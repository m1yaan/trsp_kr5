def test_connect_valid_username(client):
    with client.websocket_connect("/ws/rooms/dev?username=ivan") as ws:
        evt = ws.receive_json()
        assert evt["type"] == "join"
        assert evt["username"] == "ivan"


def test_send_message(client):
    with client.websocket_connect("/ws/rooms/dev?username=ivan") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Привет комнате"})
        msg = ws.receive_json()
        assert msg["type"] == "message"
        assert msg["room_id"] == "dev"
        assert msg["text"] == "Привет комнате"


def test_broadcast_to_two_clients(client):
    with client.websocket_connect("/ws/rooms/dev?username=ivan") as a:
        a.receive_json()
        with client.websocket_connect("/ws/rooms/dev?username=olga") as b:
            a.receive_json()
            b.receive_json()
            a.send_json({"type": "message", "text": "Общий текст"})
            m1 = a.receive_json()
            m2 = b.receive_json()
            assert m1 == m2


def test_isolated_rooms(client):
    with client.websocket_connect("/ws/rooms/a?username=u1") as ws_a:
        ws_a.receive_json()
        with client.websocket_connect("/ws/rooms/b?username=u2") as ws_b:
            ws_b.receive_json()
            ws_a.send_json({"type": "message", "text": "только A"})
            assert ws_a.receive_json()["room_id"] == "a"
            ws_b.send_json({"type": "message", "text": "только B"})
            assert ws_b.receive_json()["room_id"] == "b"


def test_long_message_error(client):
    with client.websocket_connect("/ws/rooms/dev?username=ivan") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "z" * 301})
        err = ws.receive_json()
        assert err["type"] == "error"
        assert err["detail"] == "Message is too long"


def test_users_list_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/dev?username=ivan") as ws:
        ws.receive_json()
    r = client.get("/rooms/dev/users")
    assert r.json()["users"] == []
