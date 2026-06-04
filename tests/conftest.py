import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.room_manager import rooms
from app.storage import task_store


@pytest.fixture
def client():
    task_store.reset()
    rooms.reset()
    with TestClient(app) as c:
        yield c
    task_store.reset()
    rooms.reset()


@pytest.fixture
def user10():
    return {"X-User-Id": "10", "X-User-Role": "user"}


@pytest.fixture
def admin1():
    return {"X-User-Id": "1", "X-User-Role": "admin"}
