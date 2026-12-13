import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import StringIO

from fastapi.testclient import TestClient

from app.main import app
from app.observability import MetricsRegistry, metrics
from app.storage import storage

client = TestClient(app)


def _capture_json_lines(action) -> list[dict]:
    buffer = StringIO()
    original = sys.stdout
    sys.stdout = buffer
    try:
        action()
    finally:
        sys.stdout = original
    return [json.loads(line) for line in buffer.getvalue().splitlines() if line.strip()]


def test_requests_emit_structured_json_with_levels_and_unique_request_ids():
    storage.clear()
    metrics.reset()

    def run_requests() -> None:
        ok = client.get("/items")
        missing = client.get("/items/99999")
        invalid = client.post("/items", json={"title": ""})
        assert ok.status_code == 200
        assert missing.status_code == 404
        assert invalid.status_code == 422
        assert ok.headers["X-Request-ID"] != missing.headers["X-Request-ID"]

    records = _capture_json_lines(run_requests)
    req_rows = [row for row in records if row.get("event") == "request"]
    assert len(req_rows) == 3

    expected_fields = {
        "ts",
        "level",
        "event",
        "request_id",
        "method",
        "path",
        "status",
        "duration_ms",
    }
    for row in req_rows:
        assert expected_fields <= set(row)
        assert datetime.fromisoformat(row["ts"]).tzinfo is not None

    assert len({row["request_id"] for row in req_rows}) == 3
    by_status = {row["status"]: row for row in req_rows}
    assert by_status[200]["level"] == "info"
    assert by_status[404]["level"] == "warning"
    assert by_status[422]["level"] == "warning"


def test_item_created_log_shares_request_id_with_http_request():
    storage.clear()
    metrics.reset()

    holder: dict[str, str] = {}

    def create_once() -> None:
        resp = client.post("/items", json={"title": "Кабель HDMI"})
        assert resp.status_code == 201
        holder["rid"] = resp.headers["X-Request-ID"]

    records = _capture_json_lines(create_once)
    events = {row["event"]: row for row in records}
    assert events["item.created"]["request_id"] == holder["rid"]
    assert events["request"]["request_id"] == holder["rid"]


def test_metrics_counts_all_requests_but_only_5xx_in_errors_total():
    storage.clear()
    metrics.reset()

    client.get("/health")
    client.get("/items/99999")
    client.post("/items", json={"title": ""})

    body = client.get("/metrics").json()
    assert body["requests_total"] == 3
    assert body["errors_total"] == 0
    assert body["status_codes"] == {"200": 1, "404": 1, "422": 1}
    assert isinstance(body["duration_ms_p95"], float)
    assert body["duration_ms_p95"] >= 0.0


def test_unhandled_exception_in_endpoint_is_logged_counted_and_reraised():
    metrics.reset()
    route_path = "/_test_crash_500"

    @app.get(route_path)
    def _crash() -> None:
        raise RuntimeError("boom")

    try:
        crash_client = TestClient(app, raise_server_exceptions=False)

        def hit_crash() -> None:
            response = crash_client.get(route_path)
            assert response.status_code == 500

        records = _capture_json_lines(hit_crash)
        err_rows = [row for row in records if row.get("event") == "request"]
        assert len(err_rows) == 1
        assert err_rows[0]["status"] == 500
        assert err_rows[0]["level"] == "error"
        assert err_rows[0]["error"] == "RuntimeError"

        snapshot = client.get("/metrics").json()
        assert snapshot["requests_total"] == 1
        assert snapshot["errors_total"] == 1
        assert snapshot["status_codes"] == {"500": 1}
    finally:
        app.router.routes = [
            route for route in app.router.routes if getattr(route, "path", None) != route_path
        ]


def test_metrics_registry_is_thread_safe_and_bounded():
    reg = MetricsRegistry(max_samples=100)

    def worker(worker_id: int) -> None:
        for i in range(50):
            code = 500 if i % 10 == 0 else (404 if worker_id % 2 == 0 else 200)
            reg.record(code, float(i))

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(worker, range(4)))

    snap = reg.snapshot()
    assert snap["requests_total"] == 200
    assert snap["errors_total"] == 20
    assert sum(snap["status_codes"].values()) == 200
    assert snap["duration_ms_p95"] >= 45.0
