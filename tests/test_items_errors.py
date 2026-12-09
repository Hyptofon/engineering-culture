from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 200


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
