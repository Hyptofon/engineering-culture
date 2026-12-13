# Runbook

## Як запустити

Запуск актуального релізу (`v0.1.1`) у контейнері з передачею обовʼязкової змінної `APP_ENV`:

```bash
docker run -d --name helpdesk -p 8000:8000 -e APP_ENV=production ghcr.io/hyptofon/engineering-culture:v0.1.1
```

Локальний запуск з кореня репозиторію (за наявності `.env` із `APP_ENV=local`):

```bash
make run
```

## Як перевірити, що сервіс живий

Перевірка HTTP-ендпойнта здоровʼя:

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Перевірка створення та читання тестової заявки (без `INTERNAL_API_KEY` маршрут `/summary` очікувано повертає `503`):

```bash
curl -fsS -X POST http://127.0.0.1:8000/items -H "Content-Type: application/json" -d '{"title":"Перевірка рунбука"}'
```

## Де логи

Сервіс не пише файли на диск і надсилає всі події старту (`APP_ENV`), запитів та помилок Uvicorn у `stdout`/`stderr`.

Перегляд останніх і поточних логів контейнера:

```bash
docker logs -n 100 -f helpdesk
```

При локальному запуску через `make run` логи виводяться безпосередньо у консоль термінала. Якщо контейнер завершився одразу після старту з кодом `3`, перевірте наявність `APP_ENV`:

```bash
docker ps -a --filter "name=helpdesk"
docker logs --tail 50 helpdesk
```

## Як відкотити реліз

Детальна процедура та перевірена репетиція задокументовані в [docs/rollback.md](rollback.md). Початкова команда для аварійного зняття проблемного контейнера `v0.1.1` і запуску попереднього стабільного образу `v0.1.0`:

```bash
docker rm -f helpdesk
docker run -d --name helpdesk -p 8000:8000 ghcr.io/hyptofon/engineering-culture:v0.1.0
curl -fsS http://127.0.0.1:8000/health
```
