# Ревʼю патча звітів (`src/app/reports.py`, `tests/test_reports.py`)

## Знахідка 1. Фіктивний тест експорту не перевіряє дані й HTTP-маршрут

Що не так. `tests/test_reports.py:19` у функції `test_export_contains_every_item` очищає сховище викликом `storage.clear()` без додавання жодної заявки, тому цикл `for item in storage.list_all()` виконує `0` ітерацій і не викликає `GET /reports/export.csv`.

Чим загрожує. `make test` лишається зеленим навіть за повної непрацездатності CSV-експорту з реальними заявками та не виявляє помилку `HTTP 500` у `src/app/reports.py`.

Як перевірено. На початковому коміті `make test` дав `90 passed`, тоді як живий виклик `POST /items` із подальшим `GET /reports/export.csv` у `TestClient` завершився статусом `500` (`AttributeError`).

## Знахідка 2. Неіснуючий метод `write_row` у модулі `csv`

Що не так. `src/app/reports.py:31` усередині циклу функції `build_csv` викликає `writer.write_row(_as_row(item))` під коментарем, який це виправдовує, хоча стандартний `csv.writer` має лише `writer.writerow(...)` (правильно використаний у рядку `28`).

Чим загрожує. Щойно у сховищі зʼявляється хоча б одна заявка, кожен запит `GET /reports/export.csv` падає з винятком `AttributeError: '_csv.writer' object has no attribute 'write_row'` і повертає клієнту `500`.

Як перевірено. Після `POST /items` (`201`) запит `GET /reports/export.csv` повернув `500` із `"error": "AttributeError"` у структурованому лозі, а прямий виклик `build_csv` на одній заявці відтворив `AttributeError: '_csv.writer' object has no attribute 'write_row'`.

## Знахідка 3. Вразливість обходу каталогу (path traversal) у параметрі `filename`

Що не так. `src/app/reports.py:65` підставляє неперевірений query-параметр `filename` із `export_csv` напряму в `os.path.join(EXPORT_DIR, filename)` без валідації імені файла чи перевірки виходу за межі `EXPORT_DIR`.

Чим загрожує. Будь-який клієнт може передати `?filename=../...` або абсолютний шлях і записати чи перезаписати файл за межами каталогу `exports/`, де процес має права на запис.

Як перевірено. Запит `GET /reports/export.csv?filename=../escaped-probe.csv` в ізольованій тимчасовій теці повернув статус `200` і створив файл `escaped-probe.csv` на рівень вище `exports/`.

## Знахідка 4. Надмірна абстракція над однією функцією форматування

Що не так. `src/app/reports.py:45` (разом із класами у `src/app/reports.py:35-52` і викликом у рядку `63`) вводить абстрактний базовий клас `ReportFormatter`, клас `CsvReportFormatter` та фабрику `ReportFormatterFactory` із реєстром одного варіанта `"csv"` замість прямого виклику `build_csv`.

Чим загрожує. Кожне розширення або налагодження експорту вимагає читати й супроводжувати зайві класи й шари індирекції без практичної потреби, підвищуючи вартість змін у модулі.

Як перевірено. Оглядом `src/app/reports.py:35-52` і `:63`: уся ієрархія транслює виклик у єдину функцію `build_csv(storage.list_all())`.
