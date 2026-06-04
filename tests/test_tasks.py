def test_create_task_ok(client, user10):
    r = client.post(
        "/tasks",
        json={
            "title": "Сделать отчёт",
            "description": "КР по серверным приложениям",
            "status": "todo",
            "priority": 3,
        },
        headers=user10,
    )
    assert r.status_code == 201
    body = r.json()
    assert body["owner_id"] == 10
    assert body["title"] == "Сделать отчёт"


def test_short_title_422(client, user10):
    r = client.post(
        "/tasks",
        json={"title": "ok", "status": "todo", "priority": 2},
        headers=user10,
    )
    assert r.status_code == 422


def test_no_header_401(client):
    r = client.post(
        "/tasks",
        json={"title": "Без авторизации", "status": "todo", "priority": 1},
    )
    assert r.status_code == 401


def test_only_own_tasks_visible(client, user10):
    client.post(
        "/tasks",
        json={"title": "Моя", "status": "todo", "priority": 2},
        headers=user10,
    )
    client.post(
        "/tasks",
        json={"title": "Другая", "status": "todo", "priority": 2},
        headers={"X-User-Id": "55", "X-User-Role": "user"},
    )
    r = client.get("/tasks", headers=user10)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["owner_id"] == 10


def test_filters(client, user10):
    client.post(
        "/tasks",
        json={"title": "Низкий todo", "status": "todo", "priority": 1},
        headers=user10,
    )
    client.post(
        "/tasks",
        json={"title": "Высокий done", "status": "done", "priority": 5},
        headers=user10,
    )
    r = client.get(
        "/tasks",
        params={"status": "done", "min_priority": 4},
        headers=user10,
    )
    items = r.json()
    assert len(items) == 1
    assert items[0]["status"] == "done"


def test_patch_status(client, user10):
    tid = client.post(
        "/tasks",
        json={"title": "На проверке", "status": "in_progress", "priority": 2},
        headers=user10,
    ).json()["id"]
    r = client.patch(
        f"/tasks/{tid}/status",
        json={"status": "done"},
        headers=user10,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_foreign_task_404(client, user10):
    client.post(
        "/tasks",
        json={"title": "Чужая", "status": "todo", "priority": 1},
        headers={"X-User-Id": "77", "X-User-Role": "user"},
    )
    assert client.get("/tasks/1", headers=user10).status_code == 404
    assert client.get("/tasks/500", headers=user10).status_code == 404


def test_delete_task(client, user10):
    tid = client.post(
        "/tasks",
        json={"title": "Удалить", "status": "todo", "priority": 1},
        headers=user10,
    ).json()["id"]
    assert client.delete(f"/tasks/{tid}", headers=user10).status_code == 204
    assert client.get(f"/tasks/{tid}", headers=user10).status_code == 404
