from concurrent.futures import ThreadPoolExecutor

import pytest

from app import archive
from app.archive import WINDOW_SECONDS, RecentWindow


def test_recent_window_survives_multiple_rotations(monkeypatch: pytest.MonkeyPatch) -> None:
    now = [1000.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: now[0])

    recent = RecentWindow()
    assert recent.observe(2) is None
    assert recent.observe(4) is None
    assert isinstance(recent.observe(6), float)

    # Перехід через WINDOW_SECONDS раніше фіксував _rotated=True назавжди і ламав кожен 3-й виклик.
    now[0] += WINDOW_SECONDS + 1.0
    assert recent.observe(10) is None
    assert recent.observe(20) is None
    assert recent.observe(30) == 20.0

    # Повторна ротація через наступний інтервал теж має скидати вікно без деградації.
    now[0] += WINDOW_SECONDS + 1.0
    assert recent.observe(5) is None
    assert recent.observe(15) is None
    assert recent.observe(25) == 15.0


def test_recent_window_rotation_on_sampling_call_does_not_divide_by_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    now = [2000.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: now[0])

    recent = RecentWindow()
    assert recent.observe(100) is None
    assert recent.observe(200) is None

    # Ротація настає рівно на 3-му виклику — вікно очищається перед записом поточного значення.
    now[0] += WINDOW_SECONDS
    assert recent.observe(12) == 12.0


def test_recent_window_includes_sampling_call_and_bounds_buffer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    now = [3000.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: now[0])

    recent = RecentWindow(max_samples=2)
    assert recent.observe(2) is None
    assert recent.observe(4) is None
    assert recent.observe(6) == 5.0

    assert recent.observe(10) is None
    assert recent.observe(14) is None
    assert recent.observe(20) == 17.0


def test_recent_window_concurrent_observations() -> None:
    recent = RecentWindow(window_seconds=0.01)

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(recent.observe, range(60)))

    samples = [value for value in results if value is not None]
    assert len(samples) == 20
    assert all(value >= 0.0 for value in samples)


@pytest.mark.parametrize(
    ("kwargs", "expected_message"),
    [
        ({"window_seconds": 0}, "window_seconds"),
        ({"sample_every": 0}, "sample_every"),
        ({"max_samples": 0}, "max_samples"),
    ],
)
def test_recent_window_rejects_invalid_parameters(
    kwargs: dict[str, int | float],
    expected_message: str,
) -> None:
    with pytest.raises(ValueError, match=expected_message):
        RecentWindow(**kwargs)
