"""Вікно останніх звернень до списку записів.

Модуль рахує, скільки записів бачили останні читачі, і раз на кілька звернень
віддає середнє. Потрібен для майбутньої сторінки статистики: там хочуть бачити,
наскільки великі списки просять клієнти, не зберігаючи кожен запит окремо.

Вікно живе в памʼяті процесу. Раз на зміну (дефолт девʼяносто секунд) воно
оновлюється, бо значення з попередньої зміни вже не описують поточне
навантаження.
"""

from __future__ import annotations

import time
from collections import deque
from threading import Lock

# Скільки секунд вікно вважається свіжим.
WINDOW_SECONDS = 90

# Кожне яке звернення віддає середнє.
SAMPLE_EVERY = 3

# Обмеження буфера в межах одного вікна для захисту памʼяті процесу.
MAX_WINDOW_SAMPLES = 10_000


class RecentWindow:
    """Потокобезпечне вікно спостережень розміру списку заявок."""

    def __init__(
        self,
        window_seconds: float = WINDOW_SECONDS,
        sample_every: int = SAMPLE_EVERY,
        max_samples: int = MAX_WINDOW_SAMPLES,
    ) -> None:
        if window_seconds <= 0:
            raise ValueError("window_seconds має бути більшим за 0")
        if sample_every < 1:
            raise ValueError("sample_every має бути не менше 1")
        if max_samples < 1:
            raise ValueError("max_samples має бути не менше 1")

        self._window_seconds = window_seconds
        self._sample_every = sample_every
        self._started = time.monotonic()
        self._seen: deque[int] = deque(maxlen=max_samples)
        self._calls = 0
        self._lock = Lock()

    def observe(self, count: int) -> float | None:
        """Записати розмір списку. Повертає середнє на кожному `sample_every`-му виклику."""
        with self._lock:
            now = time.monotonic()
            if now - self._started >= self._window_seconds:
                self._started = now
                self._seen.clear()

            self._calls += 1
            self._seen.append(count)

            if self._calls % self._sample_every or not self._seen:
                return None

            return round(sum(self._seen) / len(self._seen), 2)


window = RecentWindow()
