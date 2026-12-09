# Журнал рев'ю

## ЛР3

Таблиця ротації рев'ю відсутня, тому для перевірки взято обидва запасні pull request курсу, а також додатково прорев'ювано відкриті PR одногрупників. У кожному PR залишено inline-коментарі до конкретних рядків дифу з позначками `blocker:`, `suggestion:` та `nit:`.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3 ([рев'ю](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#pullrequestreview-6243538005))  
  Запасний PR курсу; ключові зауваження стосуються ламаючої зміни контракту API та тестів, які пропускають дефекти.
  - `blocker` (`src/app/main.py:21`): зміна формату відповіді `GET /items` із `list[Item]` на `ItemPage` ламає клієнтів, що очікують масив, а тест `tests/test_items.py` не впав лише через слабку перевірку `json() != []`; запропоновано зберегти список із заголовком `X-Total-Count` (або окремим маршрутом) чи явно оновити контракт і старий тест на `json()["items"]`.
  - `blocker` (`tests/test_pagination.py:26`): `test_limit_is_capped` створює лише 1 запис, тому `len <= 100` завжди істинна навіть без обмеження ліміту; запропоновано тест на 105 записах із перевіркою `status_code == 200`, `len(items) == 100` і `total == 105`.
  - `suggestion` (`src/app/main.py:22`): `limit=0` пропускається навіть за наявності `ge=0` і зациклює клієнтську пагінацію; запропоновано `Query(default=20, ge=1)` для `limit` і `ge=0` для `offset` без `le=100`, щоб зберегти тихе обрізання `limit > 100` до `100`.
  - `nit` (`src/app/models.py:26`): у `ItemPage` варто повертати фактичні `limit` та `offset`, щоб клієнт бачив застосований сервером ліміт після обрізання.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4 ([рев'ю](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#pullrequestreview-6243538709))  
  Запасний PR курсу; ключові зауваження стосуються гонитви потоків при частковому оновленні, обробки `null` і логіки переходів стану.
  - `blocker` (`src/app/main.py:59`): читання через `storage.get(item_id)` і наступний запис у `storage._items[item_id]` без блокування створюють стан гонитви (`lost update`) при паралельних `PATCH`; запропоновано перенести операцію в атомарний метод `ItemStorage.update(item_id, changes)` під `threading.Lock`.
  - `suggestion` (`src/app/main.py:44`): за переходу на `ItemUpdate` із `None` за замовчуванням явний `null` у тілі запиту (`{"description": null}`) може пройти в `Item(...)` і викликати `500 ValidationError` або затерти поле; запропоновано `model_dump(exclude_unset=True)` + `model_copy(update=changes)` і заборону `None` на рівні схеми (`TypedDict(total=False)`), щоб отримувати стабільний `422`.
  - `suggestion` (`src/app/main.py:60`): перевіряється лише кінцевий статус `updated.status == ItemStatus.done`, через що повторне оновлення вже закритого запису знову друкує повідомлення про закриття; запропоновано перевіряти саме перехід стану і замінити `print` на `logging`.
  - `nit` (`tests/test_update.py:17`): тест перевіряє лише `title` у відповіді `PATCH`; запропоновано додатково звіряти збереження через `GET /items/{item_id}`, незмінність `description`, `status` і `created_at`, а також додати тести на `404` та `422` для `null` і порожнього `title`.

- https://github.com/AlinaSalovyk/engineering-culture-2026-template/pull/18 ([рев'ю](https://github.com/AlinaSalovyk/engineering-culture-2026-template/pull/18#pullrequestreview-6249030984))  
  Додаткове рев'ю PR рефакторингу та ADR одногрупниці (5 inline-коментарів); поведінка розрахунку збережена, ключові зауваження стосуються розбіжності ADR із `Makefile`, явності доменних таблиць та раннього виходу.
  - `suggestion` (`docs/adr/0001-code-style.md:27`): у ADR зазначено, що `make install` ставить хуки в `.git/hooks/pre-commit`, хоча ціль `install` у `Makefile` встановлює лише залежності Python; запропоновано уточнити команду встановлення хуків (`pre-commit install`) або додати її в `Makefile`.
  - `suggestion` (`legacy/pricing.py:26`): відомий бізнес-регіон `"international"` не вказано в `DELIVERY_RATES`, а сховано в `DEFAULT_DELIVERY_RATES`; запропоновано додати `"international"` явно в таблицю (зберігши fallback) і розглянути `NamedTuple` замість позиційних кортежів.
  - `suggestion` (`legacy/pricing.py:45`): за відсутності `customer_type` у `CUSTOMER_DISCOUNTS` функція все одно розпаковує `(0.0, 0.0)`, перевіряє пороги й виконує `total - total * 0.0`; запропоновано явний early return, якщо ключ не знайдено.
  - `nit` (`docs/adr/0002-pricing-refactoring.md:5`): статус ADR залишився `Запропоновано` на відміну від `Прийнято` у `0001`; запропоновано оновити його перед злиттям у `main`.
  - `nit` (`legacy/pricing.py:35`): `item["quantity"]` читається тричі, а `<= 0` змінює поведінку на `NaN`; запропоновано локальні змінні `quantity`, `price` й умову `not (quantity > 0 and price > 0)`.

- https://github.com/kostiantyn-oa/engineering-culture-2026-kn42-pineapple/pull/19 ([рев'ю](https://github.com/kostiantyn-oa/engineering-culture-2026-kn42-pineapple/pull/19#pullrequestreview-6265616773))  
  Додаткове рев'ю PR рефакторингу та ADR одногрупника (4 inline-коментарі); поведінка розрахунку й циклічне додавання флоатів збережені коректно, ключові зауваження стосуються доменного моделювання, точності для `NaN` та припущення в ADR про ЛР4.
  - `suggestion` (`legacy/pricing.py:15`): у коментарі над `CUSTOMER_DISCOUNTS` зашито пороги `500` і `1000`, а позиційні кортежі `(medium, large)` мають зворотний порядок до умов перевірки; запропоновано замінити кортежі на `NamedTuple`.
  - `nit` (`legacy/pricing.py:39`): docstring у рядку 38 не згадує від'ємні значення, `item["quantity"]` читається тричі, а `<= 0` змінює поведінку для `NaN`; запропоновано локальні змінні `quantity`, `price`, умову `not (quantity > 0 and price > 0)` та уточнений docstring.
  - `suggestion` (`legacy/pricing.py:73`): відомий із тестів регіон `"international"` не названий у коді й злитий із довільним невідомим регіоном; запропоновано звести доставку в таблицю `DELIVERY_RATES` із явним ключем `"international"` (зі збереженням fallback).
  - `suggestion` (`docs/adr/0002-pricing-refactoring.md:49`): формулювання про тестування окремих внутрішніх функцій на ЛР4 створить `ImportError` під час мутаційного тестування, де підміняється весь модуль і лишається лише `calculate_order_total`; запропоновано уточнити, що граничні тести мають іти через публічну функцію, а в рядку 39 згадати поріг кількості `10` та `0`.
