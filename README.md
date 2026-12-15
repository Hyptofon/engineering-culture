[![CI](https://github.com/Hyptofon/engineering-culture/actions/workflows/ci.yml/badge.svg)](https://github.com/Hyptofon/engineering-culture/actions/workflows/ci.yml)

# Helpdesk кафедри

## Призначення

Helpdesk кафедри — HTTP-сервіс на FastAPI для реєстрації та супроводу заявок студентів і працівників кафедри щодо технічних проблем. Користувачі можуть створювати заявки (наприклад, «Проєктор не показує зображення»), фільтрувати та сортувати список звернень, оновлювати статуси або видаляти помилкові записи. Усі дані зберігаються в оперативній памʼяті процесу (`DEFAULT_MAX_ITEMS = 10_000`) до перезапуску без зовнішньої бази даних. Службовий маршрут `GET /summary` надає текстове зведення поточних заявок для розсилки за внутрішнім ключем.

## Вимоги

- **Git** і **GNU Make** (`make`).
- **Windows (PowerShell):** менеджер пакетів **`uv`** (`winget install --id astral-sh.uv -e`, після встановлення перезапустіть термінал для оновлення `PATH`). `Makefile` сам створить віртуальне оточення з **Python 3.12** через `uv`.
- **Linux або WSL:** **Python 3.12+** із модулем `venv` і `pip`.
- **GitHub Codespaces:** готове оточення доступне через **Code → Codespaces**.
- **Docker** (Docker Desktop або Docker Engine) — потрібен для запуску готового релізу з GHCR або локальної збірки контейнера (`make build`).

## Запуск

1. Клонуйте репозиторій і **перед першим запуском** скопіюйте `.env.example` у `.env` (без змінної `APP_ENV` сервер зупиняється на старті з `RuntimeError`):

   Linux / WSL / Git Bash:

   ```sh
   git clone https://github.com/Hyptofon/engineering-culture.git
   cd engineering-culture
   cp .env.example .env
   ```

   Windows PowerShell:

   ```powershell
   git clone https://github.com/Hyptofon/engineering-culture.git
   cd engineering-culture
   Copy-Item .env.example .env
   ```

2. Відкрийте `.env` та задайте **`APP_ENV=local`** (за потреби можна також задати `APP_NAME=Helpdesk кафедри` або інший `APP_PORT`). Після цього запустіть сервіс:

   ```sh
   make run
   ```

   Перший запуск створить віртуальне оточення, установить залежності з `pyproject.toml` і підніме сервер за адресою `http://127.0.0.1:8000`.

3. Перевірте стан сервісу на `http://127.0.0.1:8000/health` (або у [документації API](http://127.0.0.1:8000/docs)):

   ```json
   {"status":"ok","version":"0.1.1"}
   ```

4. Доступні ендпойнти API:

   | Метод і шлях | Що робить | Примітки |
   | --- | --- | --- |
   | `GET /health` | Перевірка стану та версії | Повертає `200` (скрипт: `python tools/healthcheck.py http://127.0.0.1:8000`) |
   | `GET /metrics` | Поточні лічильники в памʼяті | Повертає `requests_total`, `errors_total` (`5xx`), `status_codes`, `duration_ms_p95` |
   | `POST /items` | Створити заявку | Поле `title` (`1..200`), `description` (`<= 2000`), `status` (`new`); повертає `201` або `507` при досягненні ліміту `10_000` |
   | `GET /items` | Отримати список заявок | Параметри `status` (`new`, `in_progress`, `done`), `q` (підрядок у `title` без урахування регістру) та `sort` (`created_at`, `-created_at`) |
   | `GET /items/{item_id}` | Переглянути одну заявку | Повертає `200` або `404` |
   | `PATCH /items/{item_id}` | Частково оновити заявку | Приймає `title`, `description`, `status`; повертає `200`, `404` або `422` |
   | `DELETE /items/{item_id}` | Видалити заявку | Повертає `204` або `404` |
   | `GET /reports/summary` | Кількість заявок за статусами | Повертає JSON зі словником `{status: count}` |
   | `GET /reports/export.csv` | Експорт списку в CSV | Опційний параметр `filename` (лише імʼя файла всередині `exports/`, за замовчуванням `items.csv`) |
   | `GET /summary` | Текстове зведення заявок | Потребує заголовок `X-Internal-Key: <INTERNAL_API_KEY>` (`503`, якщо ключ не заданий; `401`, якщо ключ не збігається) |

   Кожна відповідь містить заголовок `X-Request-ID`, а події пишуться в `stdout` по одному рядку JSON (`ts`, `level`, `event`, `request_id`, `status`, `duration_ms`).

### Запуск із релізу

Щоб підняти сервіс із публічного образу без клонування репозиторію й локального Python:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=local ghcr.io/hyptofon/engineering-culture:v0.1.1
```

Після старту `http://127.0.0.1:8000/health` повертає `{"status":"ok","version":"0.1.1"}`. Для продакшн-оточення передайте `-e APP_ENV=production`.

## Конфігурація

Локальний файл `.env` обовʼязковий для запуску через `make run`, тому що ключ `APP_ENV=` у `.env.example` порожній і **не має значення за замовчуванням**. Для всіх інших порожніх ключів у `.env` застосунок бере значення за замовчуванням із `src/app/config.py` або `src/app/summary.py` (зокрема типова назва у `/openapi.json` та при старті — `Starter Service`, яку за бажанням можна змінити через `APP_NAME`).

| Змінна | Призначення | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва сервісу в лозі старту та OpenAPI | `Starter Service` |
| `APP_ENV` | Назва оточення при старті | **Обовʼязкова**, без значення за замовчуванням (`local` для розробки) |
| `APP_HOST` | Адреса, на якій слухає сервер | `127.0.0.1` (у Docker `0.0.0.0`) |
| `APP_PORT` | Порт сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень логів Uvicorn | `info` |
| `APP_RELOAD` | Автоперезапуск після зміни коду | `0` напряму, `make run` задає `1` |
| `INTERNAL_API_KEY` | Секрет для `GET /summary` у заголовку `X-Internal-Key` | Не задано (маршрут повертає `503`) |

Файл `.env` додано до `.gitignore` і не потрапляє в git. У прикладах і тестах використовуйте лише вигадані заявки.

## Тести

У корені репозиторію виконайте:

```sh
make test
make lint
```

Очікуваний результат: `make test` запускає 104 тести (`104 passed` — тести API, пошуку, звітів/CSV, спостережуваності та `/metrics`, `tools/healthcheck.py`, сховища, `/summary` і модуля `legacy/pricing.py`), а `make lint` перевіряє форматування та правила Ruff і завершується з `All checks passed!`.

## Документація

Інженерна документація зберігається в каталозі [docs/](docs/) ([docs/index.md](docs/index.md)) і публікується на сайті GitHub Pages: **https://hyptofon.github.io/engineering-culture/**.

- [Runbook](docs/runbook.md) — команди запуску, перевірки стану, перегляду логів і відкату.
- [Цілі надійності (SLO)](docs/slo.md) — вимірювані SLI, цілі, error budget та результати навантаження.
- [Порядок і репетиція відкату](docs/rollback.md) — розбір падіння `v0.1.1` без `APP_ENV` та відновлення `v0.1.0`.
- [Безпека сервісу](docs/security.md) — модель загроз, інцидент із ключем, оновлення залежностей та OWASP `A06:2025`.
- [Розбір пайплайна CI](docs/ci.md) — три зафіксовані дефекти workflow та їх усунення.
- [Архітектурні рішення (ADR)](docs/adr/0003-bounded-items-and-storage-cap.md) — оформлені рішення репозиторію (`0001`–`0003`).
- [Onboarding](docs/onboarding.md) — результати взаємної перевірки README з обох боків.
- [Ревʼю AI-патча](docs/ai-review.md) — аудит згенерованого коду звітів і чотири зафіксовані знахідки.
- [Журнал роботи з AI](docs/ai-log/2026-12-15-items-search.md) — процес реалізації пошуку за назвою (`GET /items?q=`).
