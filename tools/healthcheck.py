#!/usr/bin/env python3
"""Перевірка доступності HTTP-сервісу за ендпойнтом /health."""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request

DEFAULT_TIMEOUT_SECONDS = 5.0


def build_health_url(base_url: str) -> str:
    """Формує повну адресу /health з базового URL сервісу."""
    cleaned = base_url.strip().rstrip("/")
    if not cleaned:
        raise ValueError("порожня адреса сервісу")
    if cleaned.endswith("/health"):
        return cleaned
    return f"{cleaned}/health"


def check_health(base_url: str, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> tuple[bool, str]:
    """Виконує GET /health із таймаутом та повертає (успіх, діагностика)."""
    try:
        url = build_health_url(base_url)
    except ValueError as error:
        return False, str(error)

    request = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response.read()
            if response.status == 200:
                return True, f"200 {url}"
            return False, f"HTTP {response.status} від {url}"
    except urllib.error.HTTPError as error:
        return False, f"HTTP {error.code} від {url}"
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        return False, f"{type(error).__name__}: {error}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Перевірка /health сервісу")
    parser.add_argument("url", help="Базова адреса сервісу, наприклад http://127.0.0.1:8000")
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="Таймаут запиту в секундах",
    )
    args = parser.parse_args(argv)

    ok, detail = check_health(args.url, timeout=args.timeout)
    if not ok:
        print(f"healthcheck failed: {detail}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
