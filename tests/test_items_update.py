import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_updates_only_the_provided_fields():
    storage.clear()
    original = client.post(
        "/items", json={"title": "Проєктор не працює", "description": "Немає зображення"}
    ).json()
    url = f"/items/{original['id']}"

    response = client.patch(url, json={"status": "in_progress"})

    assert response.status_code == 200
    assert response.json() == {**original, "status": "in_progress"}
    assert client.get(url).json() == response.json()


def test_patch_on_missing_item_returns_not_found():
    storage.clear()

    assert client.patch("/items/1", json={"title": "Нова назва"}).status_code == 404


@pytest.mark.parametrize("payload", [{"title": ""}, {"status": "invalid"}, {"description": None}])
def test_invalid_patch_leaves_item_unchanged(payload):
    storage.clear()
    original = client.post("/items", json={"title": "Відсутній звук"}).json()
    url = f"/items/{original['id']}"

    assert client.patch(url, json=payload).status_code == 422
    assert client.get(url).json() == original
