# Демонстрационный гид к защите ЛР4

**Проект:** OptimusPrime — Django-сайт `OptimusPrime/IGI/LR5`.  
**Артефакты тестирования:** каталог `lab4/`.  
**Рабочий каталог:** `OptimusPrime/IGI/LR5` (от корня репозитория).  
**Главные документы:** `lab4/REPORT.md`, `lab4/README.md`, `lab4/reports/ui-matrix.md`, `lab4/reports/security-report.md`.

Код приложения не изменялся. UI-тесты работают на тестовой БД Django; API и security — на изолированной копии `lab4/db/api_test.sqlite3` через `lab4/settings_test.py`; рабочая `db.sqlite3` этими проверками не используется.

---

## 1. Объект, направления и изоляция БД

**Файлы:** `lab4/REPORT.md`, `lab4/README.md`, `lab4/settings_test.py`.

**Команда:**

```bash
cd OptimusPrime/IGI/LR5
sed -n '1,32p' lab4/REPORT.md
sed -n '1,31p' lab4/README.md
grep -n 'NAME' lab4/settings_test.py
```

**Ожидаемый результат:**

- в отчёте три направления: UI Playwright, HTTP/Postman (Newman), безопасность;
- стенд: Python 3.14, Django 6.0.5, SQLite; Playwright 1.65.2 (Chromium 159, Firefox 159, WebKit 27.2); Newman 6.2.3 / Node.js 24;
- `settings_test.py` переопределяет `DATABASES["default"]["NAME"]` на `BASE_DIR / "lab4" / "db" / "api_test.sqlite3"`;
- в README: структура `lab4/`, команды запуска, предупреждение про `PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` для WebKit.

**Подготовка тестовой БД (один раз, если копии ещё нет):**

```bash
cp db.sqlite3 lab4/db/api_test.sqlite3
PYTHONPATH=. DJANGO_SETTINGS_MODULE=lab4.settings_test \
  ../../venv/bin/python lab4/scripts/seed_api_db.py
```

**Ожидаемый результат:** в конце вывода:

```text
database=.../lab4/db/api_test.sqlite3
admin=api_admin password=ApiAdmin123! ...
user=api_user password=ApiUser123! ...
product_id=7 product_name=Сырник
```

**Запуск тестового сервера (отдельный терминал):**

```bash
PYTHONPATH=. DJANGO_SETTINGS_MODULE=lab4.settings_test \
  ../../venv/bin/python manage.py runserver 127.0.0.1:8001 --noreload
```

**Ожидаемый результат:** `Starting development server at http://127.0.0.1:8001/`, `Quit the server with CONTROL-C`. Сервер должен работать, пока выполняются Newman и security-проверки.

**Что сказать на защите:**

- lab4 — это только артефакты тестирования, код приложения не менялся;
- API/security работают на копии БД, потому что создают и удаляют пользователей, товары и сотрудников; рабочую БД нельзя использовать для таких проверок;
- UI-тесты используют `StaticLiveServerTestCase`, Django сам создаёт тестовую БД и не затрагивает рабочую;
- предусловия: `api_admin / ApiAdmin123!`, `api_user / ApiUser123!`, товар `id=7` — «Сырник».

**Возможные вопросы:**

- «Вы точно не меняли `db.sqlite3`?» — проверки lab4 используют `lab4.settings_test` и копию; UI — тестовую БД Django. Рабочая БД не является целью этих команд.
- «Зачем нужен отдельный `settings_test.py`?» — чтобы одним переопределением `NAME` направить все ORM-операции в копию и не рисковать рабочими данными.
- «Почему сервер на 8001?» — так зафиксировано в `environment.json`, `README.md` и security-скриптах; все команды используют один base URL.

---

## 2. UI-автотесты Playwright

**Файлы:** `lab4/ui/tests.py`, `lab4/ui/base_test.py`, `lab4/ui/pages/`, `lab4/reports/ui-chromium.log`.

**Команда — количество тестов:**

```bash
grep -c '    def test_' lab4/ui/tests.py
```

**Ожидаемый результат:** `15`.

**Команда — прогон в Chromium:**

```bash
BROWSER=chromium PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 \
  ../../venv/bin/python manage.py test lab4.ui -v 2
```

**Ожидаемый результат:**

```text
Ran 15 tests ...
FAILED (failures=6)
```

То есть 9 тестов проходят, 6 падают. Те же 6 падений — в Firefox и WebKit.

**Команда — разбор готового лога:**

```bash
grep -E '^test_[0-9]+_.*\.\.\. (ok|FAIL)$' lab4/reports/ui-chromium.log
```

**Ожидаемый результат:** 15 строк, из них 9 `ok` и 6 `FAIL`:

```text
test_01_home_navigation_and_hover ... ok
test_02_favicon_and_css_available ... ok
test_03_logo_leads_to_home ... FAIL
test_04_login_focus_and_profile ... ok
test_05_invalid_login_shows_error ... ok
test_06_mobile_viewport_has_no_horizontal_overflow ... FAIL
test_07_many_products_and_long_name ... ok
test_08_empty_catalog_and_news_states ... ok
test_09_contacts_pagination_search_and_sort ... ok
test_10_key_pages_have_no_console_or_same_origin_errors ... ok
test_11_add_to_cart_leads_to_cart ... FAIL
test_12_checkout_page_opens ... FAIL
test_13_logout_button_is_available ... FAIL
test_14_long_and_short_news_text ... ok
test_15_mobile_emulation_uses_viewport_meta ... FAIL
```

**Что проверяют тесты:**

- навигация по шапке, hover, переходы «Главная ↔ Товары»;
- favicon и CSS с кодом 200 и корректным `Content-Type`;
- фокус в поле логина, успешный вход, профиль, ошибка неверного пароля;
- 26 товаров, длинное название, перенос текста, отсутствие переполнения на десктопе;
- пустой каталог и отсутствие новостей — понятные пустые состояния;
- контакты: пагинация, поиск, сброс, сортировка;
- 8 ключевых страниц: нет 4xx/5xx, JS-ошибок и ошибок console (внешние ресурсы исключены);
- новости с коротким и очень длинным текстом;
- корзина, checkout, выход, mobile viewport.

**Что сказать на защите:**

- используется Page Object (`lab4/ui/pages/`), явные ожидания Playwright, скриншот при падении, сбор `console`, `pageerror` и ответов ≥ 400;
- 6 падений — это дефекты приложения, а не окружения: они одинаковы во всех трёх движках;
- тесты не «подогнаны» под текущее поведение: наоборот, они фиксируют расхождение с ожидаемым контрактом;
- скриншоты падений лежат в `lab4/screenshots/chromium/`, `firefox/`, `webkit/`; по 7 файлов на браузер (6 падений + mobile-снимок для `test_15`).

**Возможные вопросы:**

- «Почему 9/15, а не 15/15?» — 6 тестов выявили реальные дефекты; задача лабораторной — найти и зафиксировать их, а не получить зелёный прогон любой ценой.
- «Тесты не флаки?» — используются явные ожидания, одинаковый набор падений во всех движках, логи и скриншоты детерминированы; это не случайные таймауты.
- «Где скриншот конкретного падения?» — например, `lab4/screenshots/chromium/lab4.ui.tests.UiTests.test_11_add_to_cart_leads_to_cart.png`.
- «Почему не тестировали Safari?» — на Linux доступен WebKit, но не Safari; WebKit — ближайший доступный движок. Это ограничение зафиксировано в `lab4/REPORT.md`, раздел 7.

---

## 3. Кроссбраузерность и mobile-эмуляция

**Файлы:** `lab4/reports/ui-matrix.md`, `lab4/reports/ui-matrix.json`, `lab4/reports/ui-<browser>.log`, `lab4/scripts/run_ui_matrix.py`.

**Команда — полная матрица:**

```bash
../../venv/bin/python lab4/scripts/run_ui_matrix.py
```

**Ожидаемый результат:** скрипт последовательно запускает 15 тестов в Chromium, Firefox и WebKit и пишет:

- `lab4/reports/ui-chromium.log`, `ui-firefox.log`, `ui-webkit.log`;
- `lab4/reports/ui-matrix.json`;
- `lab4/reports/ui-matrix.md`;
- итог в консоли: в каждом браузере `9 pass / 6 fail`.

**Команда — проверка матрицы без повторного прогона:**

```bash
jq -r '.browsers | to_entries[] |
  [.key,
   ([.value.results[]] | map(select(. == "ok")) | length),
   ([.value.results[]] | map(select(. == "FAIL")) | length)] | @tsv' \
  lab4/reports/ui-matrix.json
```

**Ожидаемый результат:**

```text
chromium	9	6
firefox	9	6
webkit	9	6
```

Итого: `45` запусков (15 × 3), `27` pass, `18` fail. Это не 18 уникальных дефектов: одни и те же 6 тестов падают в трёх браузерах.

**Команда — таблица:**

```bash
sed -n '1,44p' lab4/reports/ui-matrix.md
```

**Ожидаемый результат:** таблица 15 тестов × 3 браузера; в сводке — по 9 pass / 6 fail; в подтверждённых дефектах — `test_03`, `test_06`, `test_11`, `test_12`, `test_13`, `test_15`.

**Mobile-детали:**

- `test_06_mobile_viewport_has_no_horizontal_overflow` — viewport `390×844`;
- факт: `scrollWidth=953` при `innerWidth=390` в Chromium и Firefox, `scrollWidth=903` в WebKit;
- `test_15_mobile_emulation_uses_viewport_meta` — эмуляция iPhone 13 (touch, mobile UA, DPR 3);
- факт: в `<head>` нет `<meta name="viewport">`, поэтому `innerWidth` не равен 390; страница открывается в режиме увеличенного рабочего стола.

**Скриншоты:**

```text
lab4/screenshots/chromium/lab4.ui.tests.UiTests.test_06_mobile_viewport_has_no_horizontal_overflow.png
lab4/screenshots/chromium/lab4.ui.tests.UiTests.test_15_mobile_emulation_uses_viewport_meta.mobile.png
lab4/screenshots/firefox/...
lab4/screenshots/webkit/...
```

**Что сказать на защите:**

- кроссбраузерность проверена тремя движками: Chromium, Firefox, WebKit;
- все 6 падений одинаковы во всех движках — дефекты не браузерные;
- единственное отличие — ширина переполнения: 953 px в Chromium/Firefox, 903 px в WebKit;
- mobile-эмуляция не заменяет проверку на физическом устройстве; это ограничение, а не «полное покрытие устройств».

**Возможные вопросы:**

- «Почему 18 падений, если дефектов 6?» — 6 тестов × 3 браузера = 18 падений; уникальных причин — 6.
- «Safari проверяли?» — нет, на Linux Safari недоступен; WebKit — не Safari, но ближайший движок. Это указано в ограничениях.
- «Почему WebKit требует переменную окружения?» — на этой машине библиотеки WebKit лежат в `~/.local/lib/playwright-deps`; без `PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` Playwright отказывается запускать движок. Это описано в `lab4/README.md`.

---

## 4. HTTP/Postman (Newman), вариант A

**Файлы:** `lab4/postman/collection.json`, `lab4/postman/environment.json`, `lab4/postman/build_collection.py`, `lab4/reports/api-report.json`, `lab4/reports/api-report.html`, `lab4/reports/api-newman.log`.

**Проверка объёма коллекции:**

```bash
grep -c 'pm.test(' lab4/postman/collection.json
jq -r '.. | objects | select(has("request")) | .name' lab4/postman/collection.json | wc -l
```

**Ожидаемый результат:** `71` assertion и `36` запросов.

**Команда — прогон Newman** (сервер на 8001 должен быть запущен):

```bash
newman run lab4/postman/collection.json \
  -e lab4/postman/environment.json \
  --ignore-redirects --working-dir . --timeout-request 15000 \
  --reporters cli,json --reporter-json-export lab4/reports/api-report.json \
  --suppress-exit-code
```

**Ожидаемый результат:**

```text
requests:   36 executed, 0 failed
assertions: 71 executed, 6 failed
```

**Команда — проверка сохранённого отчёта:**

```bash
jq '.run.stats |
  {requests: .requests.total,
   failed_requests: .requests.failed,
   assertions: .assertions.total,
   failed_assertions: .assertions.failed}' \
  lab4/reports/api-report.json
```

**Ожидаемый результат:**

```json
{
  "requests": 36,
  "failed_requests": 0,
  "assertions": 71,
  "failed_assertions": 6
}
```

**Команда — HTML-отчёт:**

```bash
../../venv/bin/python lab4/postman/report_html.py
```

**Ожидаемый результат:** `written .../lab4/reports/api-report.html`; открыть файл в браузере. В карточках — 36 запросов, 65 пройденных и 6 проваленных assertion. В таблице 6 красных строк assertion; красные коды ответов могут быть и у ожидаемых 4xx/5xx, поэтому ориентируйтесь на карточку «assertions провалено» и строки `✗`.

**Шесть падений — это позитивные ожидания известных дефектов:**

| Проверка | Факт | Ожидание | Причина |
|---|---:|---:|---|
| `POST /cart/add/7/` | 500 | 302 | `NoReverseMatch('cart_view')` после создания позиции |
| `POST /cart/update/<id>/` | 500 | 302 | та же ошибка `cart_view` |
| `GET /cart/remove/<id>/` | 500 | 302 | та же ошибка `cart_view` |
| `GET /checkout/` | 500 | 200 | нет шаблона `checkout.html` |
| `GET /privacy/` | 500 | 200 | нет шаблона `privacy.html` |
| `GET /control-panel/` | 500 | 200 | нет шаблона `onsite_admin.html` |

При этом проверки-фиксаторы тех же дефектов проходят, например «дефект зафиксирован: сейчас возвращается 500 (NoReverseMatch cart_view)». Поэтому 6 assertion fail — это не ошибка коллекции, а корректная фиксация дефектов.

**Что сказать на защите:**

- полноценного token/JSON API у проекта нет; единственный JSON-эндпоинт — `POST /contacts/` (multipart, фото + website `.html`/`.php`);
- поэтому по согласованному варианту A коллекция проверяет существующие HTML/redirect-эндпоинты;
- авторизация: `POST /login/` → `sessionid` из `Set-Cookie`, далее cookie отправляется автоматически;
- CSRF: `csrftoken` из cookie + поле `csrfmiddlewaretoken` или заголовок `X-CSRFToken`;
- `--ignore-redirects` обязателен: коллекция проверяет сами коды 302, а не конечную страницу;
- 36 запросов выполнились, 0 сетевых ошибок; 6 assertion fail — известные дефекты.

**Возможные вопросы:**

- «Почему 6 fail, если запросы выполнились?» — `requests.failed = 0` — это сетевые/транспортные ошибки; `assertions.failed = 6` — несоответствие ожидаемому коду/телу. Это разные счётчики.
- «Зачем `--suppress-exit-code`?» — чтобы Newman не завершался с ненулевым кодом и отчёт гарантированно сохранился; результат всё равно виден в assertions.
- «Почему не тестировали REST-контракт?» — в проекте нет DRF/JWT/token API; вариант A проверяет поведение существующих HTML-маршрутов. Это ограничение зафиксировано в `lab4/REPORT.md`, раздел 7.
- «Где доказательство каждого падения?» — `lab4/reports/api-report.html`, `api-report.json`, `api-newman.log`; в HTML по каждому запросу видно assertion и текст ошибки.

---

## 5. Безопасность

**Файлы:** `lab4/security/check_security.py`, `lab4/security/build_report.py`, `lab4/reports/security-report.md`, `lab4/reports/security-results.json`, `lab4/reports/security-debug-500.html`.

**Команда** (сервер на 8001 должен быть запущен):

```bash
../../venv/bin/python lab4/security/check_security.py
../../venv/bin/python lab4/security/build_report.py
```

**Ожидаемый результат:**

- первый скрипт выполняет 23 проверки и печатает строки `[PASS]`, `[FAIL]`, `[INFO]`;
- в конце: `written .../lab4/reports/security-results.json`;
- второй скрипт: `written .../lab4/reports/security-report.md`.

**Команда — проверка счётчиков:**

```bash
jq -r '.results | group_by(.status)[] | "\(.[0].status): \(length)"' \
  lab4/reports/security-results.json
```

**Ожидаемый результат:**

```text
FAIL: 9
INFO: 4
PASS: 10
```

Итого 23 проверки: 10 PASS, 9 FAIL, 4 INFO.

**Восемь находок `S-01…S-08`:**

| ID | Важность | Находка |
|---|---|---|
| S-01 | Высокая | `DEBUG=True`: на 500 отдаются traceback, абсолютные пути и настройки (SECRET_KEY маскируется) |
| S-02 | Высокая | IDOR корзины: аноним удалил чужую позицию, другой пользователь изменил количество |
| S-03 | Высокая | Мутации через GET: `GET /cart/add/7/` создаёт позицию, `GET /admin-panel/delete/product/<id>/` удаляет товар |
| S-04 | Средняя | `POST /contacts/` без авторизации создаёт сотрудника (200) |
| S-05 | Средняя | `SECRET_KEY` в коде, `ALLOWED_HOSTS=['*']`, `CSRF_TRUSTED_ORIGINS=['https://*.loca.lt']` |
| S-06 | Средняя | Нет CSP, HSTS, Permissions-Policy; `sessionid`/`csrftoken` без `Secure` |
| S-07 | Низкая | Логирование только в console; входы, отказы и удаления не фиксируются |
| S-08 | Информационная | Обычный пользователь получает 302 на `/login/` вместо 403 |

**Команда — показать подтверждение DEBUG-утечки:**

```bash
ls -l lab4/reports/security-debug-500.html
grep -nE 'TemplateDoesNotExist|/checkout/' \
  lab4/reports/security-debug-500.html | head -5
grep -nE 'DEBUG = True' lab4/reports/security-debug-500.html | head -3
```

**Ожидаемый результат:** файл существует; первый `grep` показывает
`TemplateDoesNotExist` и `/checkout/`, второй — строку с `DEBUG = True`.
Это сохранённая DEBUG-страница для D-04. `NoReverseMatch('cart_view')` — это
отдельная ошибка D-03 (cart add/update/remove), не путайте её с этим файлом.
`SECRET_KEY` Django маскирует — это отдельно отмечено в отчёте, не выдавайте
маскировку за «всё безопасно».

**Что сказать на защите:**

- проверялись доступ без авторизации, доступ обычного пользователя к админ-разделам, IDOR корзины, изменение состояния через GET, утечка отладочной информации, заголовки безопасности, cookie, публичный JSON-эндпоинт и логирование;
- 23 проверки — это не 23 находки: одна находка может подтверждаться несколькими проверками;
- 8 уникальных находок: 3 High, 3 Medium, 1 Low, 1 Info;
- **важно:** IDOR и CSRF-через-GET срабатывают, несмотря на HTTP 500. Запись в БД меняется до падения `redirect('cart_view')`; поэтому 500 нельзя трактовать как «атака не удалась». Это подробно описано в `lab4/REPORT.md`, раздел 5, и `security-report.md`, S-02/S-03;
- это не полный пентест: не проверялись SQL-инъекции, хранимый XSS, подбор паролей, конфигурация production-сервера; тестовый сервер работал по HTTP с `DEBUG=True`.

**Возможные вопросы:**

- «Почему S-01 High, если SECRET_KEY не утёк?» — утекают traceback, абсолютные пути и настройки; это облегчает атаку, даже без самого ключа.
- «Почему IDOR/CSRF считаются успешными, если ответ 500?» — состояние БД изменилось до исключения; проверка через ORM это подтверждает. Ответ 500 маскирует успешную атаку.
- «Почему S-08 Info, а не Medium?» — доступ фактически закрыт (302 на логин), но код ответа неверен; это семантическая/UX-проблема, а не обход авторизации.
- «Скрипт не портит рабочую БД?» — нет, он использует `lab4.settings_test` и копию; временные пользователи/товар удаляются после проверок.

---

## 6. Дефекты приложения

**Файлы:** `lab4/REPORT.md`, раздел 3; `lab4/reports/ui-matrix.md`; `lab4/reports/api-report.html`; `lab4/reports/security-report.md`.

**Команда:**

```bash
sed -n '63,76p' lab4/REPORT.md
```

**Ожидаемый результат:** таблица `D-01…D-08` с серьёзностью, описанием и подтверждением.

| ID | Важность | Дефект | Где подтверждён |
|---|---|---|---|
| D-01 | Низкая | Логотип в шапке — не ссылка на главную | `test_03` |
| D-02 | Высокая | Горизонтальное переполнение на мобильной ширине | `test_06`: `scrollWidth=953` при `innerWidth=390` (WebKit 903) |
| D-03 | Критическая | Добавление в корзину падает с 500 после создания позиции | `test_11`; API `cart/add`, `cart/update`, `cart/remove`; `NoReverseMatch('cart_view')` |
| D-04 | Критическая | `/checkout/` возвращает 500 | `test_12`; API `/checkout/`; нет `checkout.html` |
| D-05 | Высокая | Кнопка выхода `disabled`, задан посторонний `formaction=/draft` | `test_13`: разлогиниться через UI нельзя |
| D-06 | Высокая | Нет `<meta name="viewport">` | `test_15`: iPhone 13 открывает страницу в режиме увеличенного рабочего стола |
| D-07 | Средняя | `/privacy/` возвращает 500 | API `/privacy/`; нет `privacy.html` |
| D-08 | Средняя | `/control-panel/` возвращает 500 | API `/control-panel/`; нет `onsite_admin.html` |

**Сводка:** 8 дефектов — 2 Critical, 3 High, 2 Medium, 1 Low. Все **Open**, исправление не выполнялось.

**Что сказать на защите:**

- 6 UI-падений и 6 API-assertion fail — это не 12 уникальных дефектов; они сходятся к 8 дефектам `D-01…D-08`;
- `D-03` — критическая: после создания `CartItem` падает `redirect('cart_view')`; при этом запись в БД уже произошла. Поэтому дефект не только ломает UI, но и маскирует IDOR/CSRF-изменения;
- `D-04`, `D-07`, `D-08` — отсутствующие шаблоны, поэтому 500 на ключевых страницах;
- `D-05` — кнопка выхода `disabled` и `formaction=/draft`, поэтому штатный logout через UI невозможен;
- security-находки `S-01…S-08` — отдельный список; не складывайте их с `D-01…D-08` и не получайте «16 дефектов»;
- дефекты не исправлялись: лабораторная посвящена тестированию; исправление потребовало бы регрессии и новой верификации.

**Возможные вопросы:**

- «Почему D-03 Critical, а не High?» — ключевой сценарий покупки полностью недоступен, плюс ошибка маскирует изменение данных.
- «Почему 8 дефектов, если падений 6+6?» — дефекты пересекаются: D-03 объясняет три API-проверки, D-04 — UI и API, D-07/D-08 — только API.
- «Какой дефект исправлять первым?» — D-03 и D-04 (Critical), затем D-02, D-05, D-06 (High) и security S-01…S-03.
- «Почему D-01 Low?» — логотип не ссылка; навигация доступна другими ссылками, критичности нет.

---

## 7. Метрики по Куликову, раздел 6.2

**Файл:** `lab4/REPORT.md`, раздел 8 «Метрики (формулы по Куликову, разд. 6.2)».

**Команда:**

```bash
sed -n '/^## 8\. Метрики/,/^## 9\. Артефакты/p' lab4/REPORT.md
```

**Ожидаемый результат:** таблица с формулами и фактическими значениями по трём направлениям. Кратко:

| Направление | Единица | `T_E` | `T_SP` |
|---|---|---:|---:|
| UI | тест-кейс (15 × 3) | `45/45 = 100%` | `27/45 = 60,0%` |
| API | assertion Newman | `71/71 = 100%` | `65/71 = 91,5%` |
| Security | проверка | `23/23 = 100%` | `10/23 = 43,5%`* |

\* 4 INFO-проверки не являются PASS. Если считать только вердикты PASS/FAIL, `T_SP = 10/19 = 52,6%`; в любом случае 9 FAIL и 8 открытых находок важнее процента.

Для API единицей выбран assertion, для security — проверка: отдельных тест-кейсов в этих направлениях нет, но формула Куликова `T_SP = успешные / фактически выполненные` применяется без изменения.

**Формулы:**

- `T_E = T_executed / T_planned × 100%` — выполнение тест-кейсов;
- `T_SP = T_success / T_total × 100%`, где `T_total` — фактически выполненные тест-кейсы, а не запланированные;
- `R_C = R_covered / R_total × 100%` — покрытие требований тест-кейсами;
- `D_Level^FTP = D_closed^Level / D_found^Level × 100%` — устранение дефектов по важности.

**Покрытие требований:**

`R_C` для lab4 **не рассчитывается**: в lab4 нет формального перечня FR/NFR с зафиксированным `R_total`. 15 UI-тестов, 36 запросов и 23 security-проверки — это не требования; подставлять их количество в знаменатель было бы некорректно. Это лучше сказать прямо, чем рисовать «100%».

**Устранение дефектов:**

```text
Critical: 0 / 2 = 0%   (D-03, D-04)
High:     0 / 3 = 0%   (D-02, D-05, D-06)
Medium:   0 / 2 = 0%   (D-07, D-08)
Low:      0 / 1 = 0%   (D-01)
Итого:    0 / 8 = 0%
```

Все дефекты Open. Security-находки `S-01…S-08` (3 High, 3 Medium, 1 Low, 1 Info) также не закрыты, но считаются отдельно и не суммируются с `D-01…D-08`.

**Стоп-фактор:**

```text
S = Yes, если T_E ≥ 25% и T_SP < 50%;
S = No  в остальных случаях.
```

- UI: `T_E=100%`, `T_SP=60,0%` → `No`;
- API: `T_E=100%`, `T_SP=91,5%` → `No`;
- Security: `T_E=100%`, `T_SP=43,5%` → `Yes` (формально по security-направлению).

Единого множества тест-кейсов для lab4 нет, поэтому стоп-фактор нельзя посчитать один раз для проекта: он показан по направлениям. `Yes` у security — сигнал приостановить security-работы до устранения находок, а не вердикт по всему релизу.

**Ориентиры финальной фазы из разд. 6.2:** `T_SP ≥ 80%`, `R_C ≥ 80%` (рекомендуется ≥ 90%), устранение Critical/High — 100%. По ним UI и security не проходят, API по `T_SP` проходит; общий релиз всё равно не готов из-за открытых Critical/High.

**Источник:** Куликов С.С. [и др.]. Тестирование программного обеспечения: учеб. пособие. Минск: БГУИР, 2019. Разд. 6.2, с. 182–191; табл. 6.b — с. 190; `T_E`, стоп-фактор и `R_C` — с. 191.

**Возможные вопросы:**

- «Почему нельзя сложить все проверки в один процент?» — UI-тест, assertion и security-проверка — разные единицы; среднее по ним не имеет смысла. Метрики считаются по направлениям.
- «Почему `R_C` нет?» — нет формального списка требований lab4; честнее признать отсутствие знаменателя, чем подставить число тестов.
- «Почему security `T_SP` 43,5%, а не 52,6%?» — 43,5% считает INFO как не-PASS; 52,6% — только PASS/FAIL. В отчёте указаны оба варианта, чтобы не было подгонки.
- «Почему `T_SP` 91,5% при 6 падениях?» — 65/71 = 91,5%; 6 assertion fail — известные дефекты, но большинство проверок проходит.
- «Почему стоп-фактор No для UI, если 18 падений?» — `T_SP=60%` не меньше 50%; стоп-фактор — формальное правило, а не оценка готовности. Релиз блокируют открытые Critical/High и падения.

---

## 8. Фикстура `test-photo.png`

**Файл:** `lab4/postman/fixtures/test-photo.png`.

**Команда — тип и размер:**

```bash
file lab4/postman/fixtures/test-photo.png
```

**Ожидаемый результат:**

```text
PNG image data, 16 x 16, 8-bit/color RGB, non-interlaced
```

**Команда — содержимое:**

```bash
python3 - <<'PY'
from PIL import Image
im = Image.open('lab4/postman/fixtures/test-photo.png')
print(im.size, im.mode, im.getpixel((0, 0)), im.getpixel((8, 8)))
PY
```

**Ожидаемый результат:**

```text
(16, 16) RGB (230, 57, 70) (230, 57, 70)
```

**Что это такое:**

- это **синтетическая** PNG-картинка 16×16, полностью залитая красным цветом `RGB(230, 57, 70)`, а не настоящая фотография;
- она используется как multipart-поле `photo` в `POST /contacts/`:
  - в Postman — запрос «POST /contacts/ — валидный сотрудник (JSON)», `build_collection.py`, строка с `{"src": "lab4/postman/fixtures/test-photo.png"}`;
  - в security — проверка публичного создания сотрудника, `check_security.py`, `files={"photo": ("photo.png", photo, "image/png")}`;
- файл нужен, потому что `ImageField`/Pillow проверяют, что загруженный файл действительно является изображением; текстовый файл с расширением `.png` не подошёл бы.

**Что доказывает фикстура:**

- endpoint принимает валидный PNG, сохраняет его и возвращает ожидаемый JSON/код;
- проверяется вся цепочка multipart-загрузки, валидации изображения и сохранения файла.

**Чего она не доказывает:**

- не проверяет реальное фото, EXIF, ориентацию, миниатюры, распознавание лиц/объектов;
- не проверяет большие файлы, лимиты размера, malware-сканирование, хранение в production;
- это детерминированная тестовая фикстура, а не «пример фотографии пользователя».

**Возможные вопросы:**

- «Это настоящее фото?» — нет, синтетический красный квадрат 16×16; так и говорите.
- «Почему не текстовый файл?» — Django/Pillow отвергнет его как невалидное изображение; нужен настоящий PNG-контейнер.
- «Почему красный?» — равномерный цвет, маленький детерминированный файл без персональных данных и лицензионных ограничений; для проверки загрузки содержимое не важно.
- «Где увидеть, как он используется?» — `lab4/postman/collection.json` (запрос `POST /contacts/ — валидный сотрудник (JSON)`), `lab4/postman/build_collection.py`, `lab4/security/check_security.py`.

---

## 9. Быстрый и полный маршрут показа

### Быстрый маршрут (без запуска сервера, 5–7 минут)

```bash
# 1. Изоляция БД
grep -n 'NAME' lab4/settings_test.py

# 2. UI: 15 тестов, 9/6
grep -E '^test_[0-9]+_.*\.\.\. (ok|FAIL)$' lab4/reports/ui-chromium.log

# 3. Матрица: 9/6 в каждом браузере
jq -r '.browsers | to_entries[] |
  [.key,
   ([.value.results[]] | map(select(. == "ok")) | length),
   ([.value.results[]] | map(select(. == "FAIL")) | length)] | @tsv' \
  lab4/reports/ui-matrix.json

# 4. API: 36 запросов, 71 assertion, 6 fail
jq '.run.stats |
  {requests: .requests.total,
   failed_requests: .requests.failed,
   assertions: .assertions.total,
   failed_assertions: .assertions.failed}' \
  lab4/reports/api-report.json

# 5. Security: 10 PASS / 9 FAIL / 4 INFO
jq -r '.results | group_by(.status)[] | "\(.[0].status): \(length)"' \
  lab4/reports/security-results.json

# 6. Фикстура
file lab4/postman/fixtures/test-photo.png
```

**Ожидаемо:** `api_test.sqlite3`; 9 ok/6 FAIL; 9/6 в трёх браузерах; 36/71/6; 10/9/4; PNG 16×16.

### Полный маршрут (с сервером)

1. Поднять сервер на 8001 (см. раздел 1).
2. Прогнать UI в одном браузере (раздел 2) — 15 тестов, 6 падений.
3. При необходимости — матрица трёх браузеров (раздел 3), это самый долгий шаг.
4. Прогнать Newman (раздел 4) — 36 запросов, 71 assertion, 6 fail.
5. Прогнать security и собрать отчёт (раздел 5) — 23 проверки, 8 находок.
6. Показать дефекты, метрики и фикстуру (разделы 6–8).

**Чего не делать:**

- не запускать API/security без сервера на 8001 — получите `Connection refused`, а не результат;
- не запускать `cp db.sqlite3 lab4/db/api_test.sqlite3`, если копия уже есть: это перезапишет подготовленную тестовую БД;
- не говорить, что 6 assertion fail — «ошибка Newman»: это зафиксированные дефекты;
- не говорить, что `R_C = 100%`: для lab4 он не рассчитывается;
- не называть `test-photo.png` настоящей фотографией;
- не складывать `D-01…D-08` и `S-01…S-08` в «16 дефектов».

---

## 10. Вопросы, которые стоит отрепетировать

| Вопрос | Короткий ответ |
|---|---|
| Почему UI 9/15, а не 15/15? | 6 тестов выявили реальные дефекты; задача — зафиксировать их, а не получить зелёный прогон. |
| Почему 18 UI-падений? | 6 тестов × 3 браузера; уникальных причин — 6. |
| Почему API 6 fail, но requests 0 failed? | `requests.failed` — сетевые ошибки; `assertions.failed` — несоответствие ожиданиям. |
| Почему 500 всё равно security-находка? | Состояние БД меняется до падения `redirect('cart_view')`; 500 маскирует IDOR/CSRF. |
| Почему `R_C` нет? | Нет формального списка FR/NFR lab4; подставлять число тестов нельзя. |
| Почему security `T_SP` 43,5%, а не 52,6%? | 43,5% — INFO как не-PASS; 52,6% — только PASS/FAIL. В отчёте оба варианта. |
| Почему `D_Level` 0%? | Все 8 дефектов Open, закрытых нет. |
| Почему фикстура — красный квадрат? | Синтетический PNG 16×16; проверяет загрузку изображения, а не реальное фото. |
| Почему не тестировали Safari? | На Linux Safari недоступен; WebKit — ближайший движок, это ограничение. |
| Почему не исправили дефекты? | Лабораторная по тестированию; исправление потребовало бы регрессии и новой верификации. |
| Почему `D-03` Critical? | Ключевой сценарий покупки недоступен, плюс ошибка маскирует изменение данных. |
| Почему `S-01` High, если SECRET_KEY замаскирован? | Утекают traceback, пути и настройки; этого достаточно для подготовки атаки. |
| Почему `POST /contacts/` одновременно API-успех и security-FAIL? | Разные проверки: API проверяет контракт (валидные данные → 200), security — авторизацию (аноним не должен создавать). |
| Почему в `lab4` нет тест-плана? | Для lab4 отдельного тест-плана нет; это лабораторная по UI/API/security, а метрики добавлены в `lab4/REPORT.md`, раздел 8. |

---

## 11. Чек-лист готовности к защите

- [ ] `lab4/REPORT.md` содержит разделы 1–9; метрики — раздел 8, артефакты — раздел 9.
- [ ] `lab4/settings_test.py` указывает на `lab4/db/api_test.sqlite3`; рабочая БД не используется.
- [ ] UI: 15 тестов, по 9 pass / 6 fail в Chromium, Firefox, WebKit.
- [ ] Матрица: 45 запусков, 27 pass, 18 fail; 6 уникальных падений.
- [ ] API: 36 запросов, 71 assertion, 65 pass / 6 fail; 6 падений — известные дефекты.
- [ ] Security: 23 проверки, 10 PASS / 9 FAIL / 4 INFO; 8 находок `S-01…S-08`.
- [ ] Дефекты: 8 `D-01…D-08`, 2 Critical / 3 High / 2 Medium / 1 Low, все Open.
- [ ] Метрики: `T_E`, `T_SP`, `R_C` (не рассчитывается), `D_Level`, стоп-фактор.
- [ ] Фикстура: PNG 16×16 RGB `(230, 57, 70)`, синтетическая, не фото.
- [ ] Готовы ответы про 500/IDOR, 6 API fail, 18 UI fail, отсутствие Safari и `R_C`.
