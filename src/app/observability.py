"""Структуроване JSON-логування та лічильники метрик у памʼяті процесу."""

from __future__ import annotations

import json
import logging
import sys
from collections import deque
from contextvars import ContextVar
from datetime import UTC, datetime
from threading import Lock
from typing import Any

LOGGER_NAME = "helpdesk"
DEFAULT_DURATION_WINDOW = 10_000
_EXTRA_FIELDS = (
    "request_id",
    "method",
    "path",
    "status",
    "duration_ms",
    "error",
    "item_id",
    "app_name",
    "app_env",
)

REQUEST_ID_VAR: ContextVar[str | None] = ContextVar("request_id", default=None)


class _StdoutHandler(logging.StreamHandler):
    """StreamHandler, який завжди пише в актуальний sys.stdout."""

    @property
    def stream(self):
        return sys.stdout

    @stream.setter
    def stream(self, _value: Any) -> None:
        pass


class JsonLogFormatter(logging.Formatter):
    """Форматує запис логера в один рядок JSON з UTC-часом."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        for key in _EXTRA_FIELDS:
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload, ensure_ascii=False)


def configure_logging() -> logging.Logger:
    """Ідемпотентно налаштовує JSON-логер на рівні INFO для stdout."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not any(isinstance(handler, _StdoutHandler) for handler in logger.handlers):
        logger.handlers.clear()
        handler = _StdoutHandler()
        handler.setFormatter(JsonLogFormatter())
        logger.addHandler(handler)
    return logger


def current_request_id() -> str | None:
    """Повертає request_id поточного HTTP-запиту або None поза запитом."""
    return REQUEST_ID_VAR.get()


def log_level_for_status(status_code: int) -> int:
    """Визначає рівень логування за кодом HTTP-відповіді."""
    if status_code >= 500:
        return logging.ERROR
    if status_code >= 400:
        return logging.WARNING
    return logging.INFO


def percentile(values: list[float], share: float) -> float:
    """Обчислює перцентиль вибірки за алгоритмом tools/load.py."""
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(share * (len(ordered) - 1))))
    return ordered[index]


class MetricsRegistry:
    """Потокобезпечні лічильники запитів і тривалостей у памʼяті процесу."""

    def __init__(self, max_samples: int = DEFAULT_DURATION_WINDOW) -> None:
        if max_samples < 1:
            raise ValueError("max_samples має бути не менше 1")
        self._lock = Lock()
        self._max_samples = max_samples
        self._requests_total = 0
        self._errors_total = 0
        self._status_codes: dict[str, int] = {}
        self._durations_ms: deque[float] = deque(maxlen=max_samples)

    def record(self, status_code: int, duration_ms: float) -> None:
        """Реєструє завершений запит; у errors_total потрапляють лише 5xx."""
        with self._lock:
            self._requests_total += 1
            if status_code >= 500:
                self._errors_total += 1
            key = str(status_code)
            self._status_codes[key] = self._status_codes.get(key, 0) + 1
            self._durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, Any]:
        """Повертає поточний знімок лічильників і p95 тривалості у мс."""
        with self._lock:
            ordered_codes = dict(sorted(self._status_codes.items(), key=lambda pair: int(pair[0])))
            durations = list(self._durations_ms)
            return {
                "requests_total": self._requests_total,
                "errors_total": self._errors_total,
                "status_codes": ordered_codes,
                "duration_ms_p95": round(percentile(durations, 0.95), 2),
            }

    def reset(self) -> None:
        """Скидає лічильники та буфер тривалостей для ізоляції тестів."""
        with self._lock:
            self._requests_total = 0
            self._errors_total = 0
            self._status_codes.clear()
            self._durations_ms.clear()


metrics = MetricsRegistry()
