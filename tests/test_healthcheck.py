import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from tools import healthcheck


def _serve_status(status_code: int, delay_seconds: float = 0.0):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if delay_seconds > 0:
                time.sleep(delay_seconds)
            if self.path == "/health":
                self.send_response(status_code)
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_build_health_url_appends_health_once():
    assert healthcheck.build_health_url("http://127.0.0.1:8000") == "http://127.0.0.1:8000/health"
    assert healthcheck.build_health_url("http://127.0.0.1:8000/") == "http://127.0.0.1:8000/health"
    assert (
        healthcheck.build_health_url("http://127.0.0.1:8000/health")
        == "http://127.0.0.1:8000/health"
    )


def test_healthcheck_returns_zero_when_service_returns_200():
    server = _serve_status(200)
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        done = subprocess.run([sys.executable, "tools/healthcheck.py", url], timeout=10)
        assert done.returncode == 0
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("status_code", [500, 503])
def test_healthcheck_returns_nonzero_on_error_status(status_code: int):
    server = _serve_status(status_code)
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        done = subprocess.run(
            [sys.executable, "tools/healthcheck.py", url],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert done.returncode != 0
        assert "Traceback" not in done.stderr
    finally:
        server.shutdown()
        server.server_close()


def test_healthcheck_returns_nonzero_on_timeout():
    server = _serve_status(200, delay_seconds=1.5)
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        done = subprocess.run(
            [sys.executable, "tools/healthcheck.py", url, "--timeout", "0.3"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert done.returncode != 0
        assert "Traceback" not in done.stderr
    finally:
        server.shutdown()
        server.server_close()


def test_healthcheck_returns_nonzero_on_unreachable_port():
    server = _serve_status(200)
    dead_port = server.server_port
    server.shutdown()
    server.server_close()

    done = subprocess.run(
        [sys.executable, "tools/healthcheck.py", f"http://127.0.0.1:{dead_port}"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert done.returncode != 0
    assert "Traceback" not in done.stderr
