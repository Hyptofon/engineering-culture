# Пайплайн

## Дефект 1. Пайплайн не запускається на pull request

**Що було не так.** У `.github/workflows/ci.yml` у блоці `on:` стояв лише тригер `push` для гілки `main` і не було тригера `pull_request`. Через це жоден job пайплайна не стартував при відкритті або оновленні PR, а в налаштуваннях захисту гілки було нічого вибирати як required status checks.

**Як побачив.** Після початкового коміту `0b014ac` у гілку `feat/tests-and-ci` і відкриття PR `#30` у вкладці Actions відпрацьовували лише «Перевірка курсу» та «Мутанти курсу», а прогонів workflow `CI` для PR не з'явилося взагалі.

**Як полагодив.** Додав `pull_request:` у секцію `on:` файлу `.github/workflows/ci.yml` у коміті `b771b51`.

## Дефект 2. У job `lint` відсутнє отримання коду репозиторію

**Що було не так.** У job `lint` першим кроком одразу йшов `actions/setup-python@v7` із `cache: pip`, а крок `actions/checkout@v7` був відсутній. На чистому раннері в каталозі робочого простору не було ні `pyproject.toml`, ні `Makefile`, тому job падав ще до запуску лінтера.

**Як побачив.** Після додавання тригера `pull_request` у прогоні `CI` `#32` (`48369538261`) job `lint` упав за 8 секунд на кроці «Поставити Python» з помилкою `No file in /home/runner/work/engineering-culture/engineering-culture matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository...`.

**Як полагодив.** Додав першим кроком у job `lint` дію `uses: actions/checkout@v7` у коміті `bdff8e5`.

## Дефект 3. Job `test` приховує падіння тестів через `continue-on-error`

**Що було не так.** На кроці `Тести` (`run: make test`) у job `test` стояло `continue-on-error: true`. Через це навіть при падінні `pytest` крок і весь job `test` завершувалися зі статусом `success`, роблячи майбутній required check фіктивним.

**Як побачив.** Навмисно зламав перевірку в `tests/test_items_errors.py` (коміт `16261d2`): у прогоні `CI` `#33` (`48369818112`) job `build` очікувано впав на кроці «Тести зі звітом покриття», тоді як job `test` на тому самому коміті завершився зеленим (`success`).

**Як полагодив.** Видалив рядок `continue-on-error: true` із кроку `Тести` в job `test` файлу `.github/workflows/ci.yml` та повернув коректну перевірку в `tests/test_items_errors.py`.
