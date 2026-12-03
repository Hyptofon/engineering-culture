from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_listing_filters_by_status_and_sorts_the_matches():
    storage.clear()
    client.post("/items", json={"title": "Перша вирішена заявка", "status": "done"})
    client.post("/items", json={"title": "Відкрита заявка", "status": "new"})
    client.post("/items", json={"title": "Остання вирішена заявка", "status": "done"})

    response = client.get("/items", params={"status": "done", "sort": "-created_at"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == [
        "Остання вирішена заявка",
        "Перша вирішена заявка",
    ]
