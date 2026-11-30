# lab4 — тестирование OptimusPrime (IGI/LR5)

Каталог содержит только артефакты тестирования. Код приложения и рабочая
`db.sqlite3` не изменялись: API/security-проверки работают с копией
`lab4/db/api_test.sqlite3` через `lab4/settings_test.py`.

## Структура

```
lab4/
├── settings_test.py          # настройки с отдельной копией БД
├── db/api_test.sqlite3       # изолированная БД для API/security
├── scripts/
│   ├── seed_api_db.py        # тестовые пользователи и товар
│   └── run_ui_matrix.py      # прогон UI-тестов в 3 браузерах + матрица
├── ui/
│   ├── base_test.py          # Playwright + LiveServer, скриншоты при падении
│   ├── tests.py              # 15 UI-тестов
│   └── pages/                # Page Object: base/home/login/products/cart/contacts
├── postman/
│   ├── build_collection.py   # генератор коллекции и окружения
│   ├── collection.json       # 36 запросов, 71 assertion
│   ├── environment.json      # base_url=http://127.0.0.1:8001
│   ├── report_html.py        # HTML-отчёт из Newman JSON
│   └── fixtures/test-photo.png
├── security/
│   ├── check_security.py     # HTTP/ORM-проверки
│   └── build_report.py       # security-report.md из JSON
├── reports/                  # логи, JSON/HTML/MD-отчёты
└── screenshots/<browser>/    # скриншоты упавших UI-тестов и mobile-эмуляции
```

## Окружение

- Python — venv проекта `OptimusPrime/venv`.
- Playwright 1.65.2: Chromium 159, Firefox 159, WebKit 27.2.
- Newman 6.2.3 (Node.js 24).
- WebKit на этой машине запускается без sudo: системные библиотеки лежат в
  `~/.local/lib/playwright-deps`, симлинки — в бандле
  `~/.cache/ms-playwright/webkit-2388/minibrowser-wpe/lib`. Поэтому для WebKit
  нужен `PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1`.

> В venv у `venv/bin/pip` устаревший shebang. Используйте
> `venv/bin/python -m pip ...`, а не `venv/bin/pip`.

## Запуск

Все команды выполняются из каталога `OptimusPrime/IGI/LR5`.

### 1. Подготовить тестовую БД

```bash
cp db.sqlite3 lab4/db/api_test.sqlite3   # если копии ещё нет
PYTHONPATH=. DJANGO_SETTINGS_MODULE=lab4.settings_test \
  ../../venv/bin/python lab4/scripts/seed_api_db.py
```

Создаются `api_admin / ApiAdmin123!` (superuser) и
`api_user / ApiUser123!`, товар `id=7` — «Сырник».

### 2. Поднять API-сервер

```bash
PYTHONPATH=. DJANGO_SETTINGS_MODULE=lab4.settings_test \
  ../../venv/bin/python manage.py runserver 127.0.0.1:8001 --noreload
```

Сервер должен работать в отдельном терминале, пока выполняются Postman и
security-проверки.

### 3. Postman / Newman

```bash
../../venv/bin/python lab4/postman/build_collection.py
newman run lab4/postman/collection.json \
  -e lab4/postman/environment.json \
  --ignore-redirects --working-dir . --timeout-request 15000 \
  --reporters cli,json --reporter-json-export lab4/reports/api-report.json \
  --suppress-exit-code
../../venv/bin/python lab4/postman/report_html.py
```

Вариант A: JSON/token API в проекте нет, поэтому коллекция проверяет
существующие HTML/redirect-эндпоинты. Авторизация — cookie `sessionid` из
`Set-Cookie` после `POST /login/`; CSRF — cookie `csrftoken` и поле
`csrfmiddlewaretoken` / заголовок `X-CSRFToken`. `--ignore-redirects`
обязателен: коллекция проверяет сами коды 302.

### 4. UI-автотесты Playwright

Один браузер:

```bash
BROWSER=chromium PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 \
  ../../venv/bin/python manage.py test lab4.ui -v 2
```

`BROWSER` — `chromium`, `firefox` или `webkit`. Матрица по трём браузерам:

```bash
../../venv/bin/python lab4/scripts/run_ui_matrix.py
```

Скрипт пишет `lab4/reports/ui-<browser>.log`, `ui-matrix.json`,
`ui-matrix.md`. Скриншоты падений — в `lab4/screenshots/<browser>/`.
Тесты используют `StaticLiveServerTestCase` и тестовую БД Django; рабочая БД
не затрагивается. `DJANGO_ALLOW_ASYNC_UNSAFE=true` выставляется в
`base_test.py` из-за sync API Playwright.

### 5. Безопасность

```bash
../../venv/bin/python lab4/security/check_security.py
../../venv/bin/python lab4/security/build_report.py
```

Скрипт создаёт временных пользователей и товар в копии БД, проверяет доступ,
IDOR, CSRF через GET, DEBUG-страницу, заголовки и cookie, публичный
`POST /contacts/`, затем удаляет временные данные. Отчёт —
`lab4/reports/security-report.md`.

## Результаты

- UI: 15 тестов × 3 браузера — по 9 pass / 6 fail; все падения вызваны
  дефектами приложения, а не окружением.
- API: 36 запросов, 71 assertion; 6 падений — ожидаемые «позитивные»
  проверки известных дефектов (cart add/update/remove, checkout, privacy,
  control-panel). Проверки-фиксаторы этих дефектов проходят.
- Безопасность: 8 находок (3 высокие, 3 средние, 1 низкая, 1 информационная).

Подробный итог — `REPORT.md` в этом каталоге.
