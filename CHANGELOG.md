# Changelog

Усі помітні зміни проєкту фіксуються у цьому файлі.

Формат за [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), версії за [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-13

### Added

- REST API сервісу заявок кафедри (Helpdesk): створення заявок (`POST /items`), фільтрація за статусом і сортування (`GET /items`), перегляд, часткове оновлення та видалення заявок за номером (`GET/PATCH/DELETE /items/{id}`).
- Ендпойнт перевірки живості `GET /health` із поточним статусом і версією сервісу.
- Потокобезпечне сховище заявок у пам'яті (`threading.Lock`) і модуль розрахунку вартості замовлень.
- Виробничий Docker-образ: закріплені залежності у `requirements.txt`, конфігурація через змінні оточення без `.env` та запуск від непривілейованого користувача `app`.
- CI/CD-пайплайн для перевірки складання образу на PR, публікації тегованого образу в GHCR і створення GitHub Release.

[unreleased]: https://github.com/Hyptofon/engineering-culture/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Hyptofon/engineering-culture/releases/tag/v0.1.0

