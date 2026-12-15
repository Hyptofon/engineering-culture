from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_case_insensitively() -> None:
    storage.clear()
    client.post("/items", json={"title": "Не працює ПроЄктор у 304"})
    client.post("/items", json={"title": "Замінити картридж"})

    upper = client.get("/items", params={"q": "ПРОЄКТОР"})
    lower = client.get("/items", params={"q": "проєктор"})

    assert upper.status_code == 200
    assert lower.status_code == 200
    assert [item["title"] for item in upper.json()] == ["Не працює ПроЄктор у 304"]
    assert [item["title"] for item in lower.json()] == ["Не працює ПроЄктор у 304"]


def test_search_combines_with_status_and_sort() -> None:
    storage.clear()
    first = client.post("/items", json={"title": "Проєктор 1", "status": "new"}).json()
    second = client.post("/items", json={"title": "Проєктор 2", "status": "done"}).json()
    third = client.post("/items", json={"title": "Проєктор 3", "status": "done"}).json()
    client.post("/items", json={"title": "Маркер для дошки", "status": "done"})

    response = client.get(
        "/items",
        params={"q": "проєктор", "status": "done", "sort": "-created_at"},
    )
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [third["id"], second["id"]]
    assert first["id"] not in [item["id"] for item in response.json()]


def test_search_empty_or_whitespace_returns_all_items() -> None:
    storage.clear()
    client.post("/items", json={"title": "Перша заявка"})
    client.post("/items", json={"title": "Друга заявка"})

    baseline = client.get("/items").json()
    empty = client.get("/items", params={"q": ""}).json()
    spaces = client.get("/items", params={"q": "   "}).json()

    assert empty == baseline
    assert spaces == baseline


def test_search_ignores_description_and_handles_no_match() -> None:
    storage.clear()
    client.post(
        "/items", json={"title": "Проблема з принтером", "description": "Потрібен проєктор"}
    )

    response = client.get("/items", params={"q": "проєктор"})
    assert response.status_code == 200
    assert response.json() == []
