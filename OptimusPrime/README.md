# OptimusPrime

Учебный Django-проект и артефакты лабораторных работ.

## Состав

```text
OptimusPrime/
├── IGI/LR5/          # Django-сайт (товары, корзина, заказы, сотрудники)
│   └── lab4/         # ЛР4: UI, API, security-тестирование
├── STRWEB/LR1/       # материалы ЛР1
└── lab4/demo_guide.md # указатель на гид ЛР4
```

## Django-сайт

Рабочий каталог: `IGI/LR5`.

```bash
cd IGI/LR5
../../venv/bin/python -m pip install -r requirements.txt
../../venv/bin/python manage.py migrate
../../venv/bin/python manage.py runserver
```

Сайт откроется на `http://127.0.0.1:8000/`.

## ЛР4

Артефакты тестирования лежат в [`IGI/LR5/lab4/`](IGI/LR5/lab4/):

- [`demo_guide.md`](IGI/LR5/lab4/demo_guide.md) — демонстрационный гид;
- [`REPORT.md`](IGI/LR5/lab4/REPORT.md) — полный отчёт;
- [`README.md`](IGI/LR5/lab4/README.md) — структура и команды запуска;
- `ui/` — 15 Playwright-тестов;
- `postman/` — 36 запросов, 71 assertion;
- `reports/` — матрица браузеров, Newman и security-отчёты;
- `screenshots/` — скриншоты падений.

Краткий путь к гиду: [`lab4/demo_guide.md`](lab4/demo_guide.md).

## Ограничения

- ЛР4 выполнялась на Linux; Safari не тестировался, вместо него WebKit.
- 6 из 15 UI-тестов падают из-за дефектов приложения — это зафиксированный результат.
- Рабочая `db.sqlite3` не используется для API/security-проверок: они работают с копией `lab4/db/api_test.sqlite3`.
