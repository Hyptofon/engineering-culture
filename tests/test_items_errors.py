from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_create_item_with_invalid_status_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Проєктор не працює", "status": "closed"})

    assert response.status_code == 422


def test_list_items_with_unknown_status_returns_422():
    storage.clear()

    response = client.get("/items?status=unknown")

    assert response.status_code == 422


def test_create_item_with_too_long_description_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Заявка", "description": "x" * 2001})

    assert response.status_code == 422


def test_patch_item_with_too_long_description_returns_422_and_preserves_item():
    storage.clear()
    original = client.post(
        "/items", json={"title": "Заявка", "description": "Короткий опис"}
    ).json()

    response = client.patch(f"/items/{original['id']}", json={"description": "x" * 2001})

    assert response.status_code == 422
    assert client.get(f"/items/{original['id']}").json() == original


def test_create_item_returns_507_when_storage_capacity_reached(monkeypatch):
    storage.clear()
    monkeypatch.setattr(storage, "_max_items", 2, raising=False)
    assert client.post("/items", json={"title": "Перша"}).status_code == 201
    assert client.post("/items", json={"title": "Друга"}).status_code == 201

    response = client.post("/items", json={"title": "Третя"})

    assert response.status_code == 507
