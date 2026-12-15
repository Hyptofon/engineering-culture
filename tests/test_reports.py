import csv
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses() -> None:
    storage.clear()
    first = client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})
    client.patch(f"/items/{first.json()['id']}", json={"status": "done"})

    counts = client.get("/reports/summary").json()
    assert counts == {"done": 1, "new": 1}


def test_export_csv_returns_created_items_and_quotes_commas(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    storage.clear()
    created = client.post("/items", json={"title": 'Заявка, з комою і "лапками"'})
    assert created.status_code == 201

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")

    rows = list(csv.reader(io.StringIO(response.text)))
    assert rows[0] == ["id", "title", "status", "created_at"]
    assert len(rows) == 2
    assert rows[1][0] == str(created.json()["id"])
    assert rows[1][1] == 'Заявка, з комою і "лапками"'
    assert rows[1][2] == "new"

    saved = tmp_path / "exports" / "items.csv"
    assert saved.is_file()
    assert saved.read_bytes().decode("utf-8") == response.text


def test_export_csv_writes_custom_safe_filename(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    storage.clear()
    client.post("/items", json={"title": "Тестова заявка"})

    response = client.get("/reports/export.csv", params={"filename": "weekly-report.csv"})
    assert response.status_code == 200
    assert (tmp_path / "exports" / "weekly-report.csv").is_file()


@pytest.mark.parametrize(
    "unsafe_name",
    [
        "../escaped.csv",
        "..\\escaped.csv",
        "nested/escaped.csv",
        "/tmp/escaped.csv",
        "C:escaped.csv",
        "..",
        ".",
        "",
        "bad\x00.csv",
    ],
)
def test_export_csv_rejects_path_traversal(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    unsafe_name: str,
) -> None:
    monkeypatch.chdir(tmp_path)
    # Очищаємо сховище без записів, щоб перевірити саме обхід шляху до циклу build_csv.
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": unsafe_name})
    assert response.status_code == 422
    assert not (tmp_path / "escaped.csv").exists()
    assert not (tmp_path / "exports").exists()
