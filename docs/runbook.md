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

Швидка перевірка доступності (код виходу `0` на HTTP `200`, `1` при відмові або таймауті):

```bash
python tools/healthcheck.py http://127.0.0.1:8000
```

Перевірка HTTP-ендпойнта здоровʼя та поточних лічильників:

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/metrics
```

Очікувана відповідь `/health`:

```json
{"status":"ok","version":"0.1.1"}
```

Перевірка створення та читання тестової заявки (без `INTERNAL_API_KEY` маршрут `/summary` очікувано повертає `503`):

```bash
curl -fsS -X POST http://127.0.0.1:8000/items -H "Content-Type: application/json" -d '{"title":"Перевірка рунбука"}'
```

## Де логи

Сервіс не пише файли на диск і надсилає події в `stdout` по одному рядку JSON на подію (власний access-лог Uvicorn вимкнено). Ключові поля: `ts` (UTC), `level` (`info`/`warning`/`error`), `event` (`service.start`, `request`, `item.created`), `request_id`, `method`, `path`, `status`, `duration_ms` (і `error` при 500).

Перегляд останніх і поточних логів контейнера та фільтрація помилок `500`:

```bash
docker logs -n 100 -f helpdesk
docker logs helpdesk 2>&1 | grep '"status": 500'
```

При локальному запуску із перенаправленням у файл (`make run > service.log 2>&1`) пошук помилок і конкретного `request_id`:

```bash
grep '"status": 500' service.log
grep '"request_id": "abcd1234"' service.log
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

## Інцидент: сервіс віддає 500

Як переконатися, що почалися серверні помилки, і знайти точний час початку та виняток у JSON-логах:

```bash
curl -fsS http://127.0.0.1:8000/metrics
grep -c '"status": 500' incident.log
grep '"status": 500' incident.log | head -1
```

Що зробити першим для локалізації причини (витяг контексту навколо `request_id` / стектрейса) та зупинки впливу через аварійний PR або відкат контейнера:

```bash
grep -A 35 '"status": 500' incident.log | head -40
git log --oneline -5 main
python tools/healthcheck.py http://127.0.0.1:8000
```

Після злиття `fix:`-PR (або тимчасового переходу на попередній реліз за [docs/rollback.md](rollback.md)) перезапустіть сервіс без перезапису журналу інциденту та підтвердьте відсутність `500` на тривалості понад 90 секунд:

```bash
python tools/load.py --seconds 120
```
