def test_me(client, user10):
    r = client.get("/users/me", headers=user10)
    assert r.status_code == 200
    assert r.json() == {"id": 10, "role": "user"}


def test_unauthorized(client):
    assert client.get("/users/me").status_code == 401


def test_user_forbidden_stats(client, user10):
    assert client.get("/admin/stats", headers=user10).status_code == 403


def test_admin_stats(client, admin1):
    client.post(
        "/tasks",
        json={"title": "Задача A", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10", "X-User-Role": "user"},
    )
    client.post(
        "/tasks",
        json={"title": "Задача B", "status": "in_progress", "priority": 2},
        headers={"X-User-Id": "20", "X-User-Role": "user"},
    )
    r = client.get("/admin/stats", headers=admin1)
    assert r.status_code == 200
    data = r.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1


def test_cannot_delete_others_task(client, user10):
    tid = client.post(
        "/tasks",
        json={"title": "Чужая X", "status": "todo", "priority": 1},
        headers={"X-User-Id": "88", "X-User-Role": "user"},
    ).json()["id"]
    assert client.delete(f"/tasks/{tid}", headers=user10).status_code == 404


def test_admin_deletes_any(client, admin1):
    tid = client.post(
        "/tasks",
        json={"title": "Чужая X", "status": "todo", "priority": 1},
        headers={"X-User-Id": "88", "X-User-Role": "user"},
    ).json()["id"]
    assert client.delete(f"/admin/tasks/{tid}", headers=admin1).status_code == 204


def test_openapi_tags(client):
    spec = client.get("/openapi.json").json()["paths"]
    for path, methods in spec.items():
        if path.startswith("/tasks"):
            for m in methods.values():
                assert "tasks" in m.get("tags", [])
        if path.startswith("/users"):
            for m in methods.values():
                assert "users" in m.get("tags", [])
        if path.startswith("/admin"):
            for m in methods.values():
                assert "admin" in m.get("tags", [])
