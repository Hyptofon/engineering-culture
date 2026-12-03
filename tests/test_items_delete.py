from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_removes_only_the_requested_item():
    storage.clear()
    removed = client.post("/items", json={"title": "Зайва заявка"}).json()
    remaining = client.post("/items", json={"title": "Актуальна заявка"}).json()

    response = client.delete(f"/items/{removed['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == [remaining]


def test_repeated_delete_returns_not_found():
    storage.clear()
    item = client.post("/items", json={"title": "Дублікат"}).json()
    url = f"/items/{item['id']}"

    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404
