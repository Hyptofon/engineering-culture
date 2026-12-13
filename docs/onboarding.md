# Onboarding

## Звіт, який написав я

Проєкт: https://github.com/LyahovchukSergiy/sensor-log
Звіт: https://github.com/LyahovchukSergiy/sensor-log/issues/1
Час проходу: 12 хвилин.

- Зафіксував розбіжності в `README.md`: у `## Вимоги` бракує Docker і вказано Node.js 18 замість `node:20-alpine`, крок 1 (`npm ci`) падає без `package-lock.json`, крок `docker build` іде до створення `config.json`, у команді `docker run` відсутні `SENSOR_LOG_TOKEN` і правильний порт контейнера `4000`, а в таблиці ендпойнтів для `POST /readings` не вказаний заголовок `X-Sensor-Token`.

## Зауваження про мій README

Звіт: https://github.com/Hyptofon/engineering-culture/issues/58

1. Локальний запуск `make run` із розділу «Запуск» падав на чистому клоні з `RuntimeError`, бо `APP_ENV=` у `.env.example` порожній, а розділ змінних оточення стояв наприкінці. Переніс створення `.env` і запис `APP_ENV=local` прямо в кроки «Запуск» до `make run` і прибрав «За потреби» з розділу «Конфігурація».
2. У «Вимогах» не був згаданий Docker (потрібний для запуску з релізу) та інструкція встановлення `uv` на Windows. Додав Docker і команду `winget install --id astral-sh.uv -e` з приміткою про перезапуск термінала.
3. Опис API охоплював лише `POST /items`, `GET /items` і `GET /items/{id}`. Додав таблицю з усіма маршрутами, включно з `PATCH /items/{item_id}`, `DELETE /items/{item_id}`, параметрами `status`/`sort` та `GET /summary` (`503`/`401`).
4. Пояснив у «Конфігурація» типову назву `APP_NAME=Starter Service`, додав очікуваний вивід `make test` (`70 passed`) і `make lint` у «Тести», привів `README.md` до 6 стандартних розділів і додав «Документація» з посиланнями на `docs/` та сайт Pages.

