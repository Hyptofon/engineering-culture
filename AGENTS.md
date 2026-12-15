# AGENTS.md

## Проєкт

Helpdesk-сервіс кафедри на FastAPI (Python 3.12+): код у `src/app/` (`main.py`, `models.py`, `storage.py`, `summary.py`, `observability.py`, `archive.py`, `config.py`), модуль тарифікації у `legacy/pricing.py`, тести у `tests/`, залежності в `pyproject.toml` і `requirements.txt`.

## Команди

`make install`, `make lint` (ruff format + check), `make test` (pytest), `make run`, `make build` (Docker). Перед кожним комітом обовʼязково виконувати `make lint` і `make test`.

## Правила

- `main` захищений: усі зміни тільки через гілки (`feat/`, `fix/`, `docs/`, `test/`, `refactor/`, `build/`, `ci/`) і pull request зі Squash and merge; коміти — Conventional Commits.
- У коді `src/app/` не використовувати `print()` — лише структуровані JSON-логи з `app.observability`.
- Нова логіка йде разом із тестами в `tests/`. Наявні тести не вимикати, не позначати `skip` і не послаблювати перевірки в них.
- Не чіпати `.env`, секрети та `.github/workflows` без окремого pull request.

## Як працювати

Спочатку короткий план у відповіді, потім малий diff по суті задачі без зайвих змін; якщо щось незрозуміло — спершу запитати, а не вигадувати API або параметри.
