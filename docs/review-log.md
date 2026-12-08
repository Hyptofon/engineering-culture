# Журнал рев'ю

## ЛР3

Таблиця ротації рев'ю відсутня, тому для перевірки взято обидва запасні pull request курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Виявив ламаючу зміну контракту `GET /items` (`list[Item]` на `ItemPage`), яку замаскував слабкий `json() != []` у наявному тесті, тест-пустушку `test_limit_is_capped` на одному записі, пропуск `limit=0` при валідації знизу та відсутність фактичних `limit`/`offset` у моделі відповіді.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Виявив стан гонитви (lost update) через неатомарне читання-запис поза блокуванням у `PATCH`, ризик `500 ValidationError` при явному `null` після переходу на опціональні поля `ItemUpdate`, повторне спрацювання логування закриття вже `done`-запису та брак перевірки збереження й незмінних полів у тесті.
