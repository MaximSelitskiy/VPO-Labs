# VPO — учебные проекты

Общий указатель по лабораторным работам. Каждая лабораторная описана отдельным демонстрационным гидом; этот файл — точка входа.

## 1. Состав репозитория

```text
VPO/
├── TacticalGameEngine/          # C++20/FTXUI: редактор тактического сценария
│   ├── docs/demo_guide.md       # ЛР3 — тестирование
│   ├── lab5/                    # ЛР5 — нагрузочное тестирование
│   │   ├── demo_guide.md
│   │   └── REPORT.md
│   └── lab5_guise.md            # быстрый указатель доказательств ЛР5
└── OptimusPrime/                # Django-сайт и веб-лабораторные
    └── IGI/LR5/
        ├── lab4/                # ЛР4 — UI/API/security-тестирование
        │   ├── demo_guide.md
        │   └── REPORT.md
        └── ...
```

## 2. Гиды по лабораторным

| ЛР | Проект | Тема | Демонстрационный гид |
|---|---|---|---|
| ЛР3 | TacticalGameEngine | План тестирования, 38 тест-кейсов, доказательства, дефекты | [`TacticalGameEngine/docs/demo_guide.md`](TacticalGameEngine/docs/demo_guide.md) |
| ЛР4 | OptimusPrime | UI Playwright, Postman/Newman, security | [`OptimusPrime/lab4/demo_guide.md`](OptimusPrime/lab4/demo_guide.md) → [`IGI/LR5/lab4/demo_guide.md`](OptimusPrime/IGI/LR5/lab4/demo_guide.md) |
| ЛР5 | TacticalGameEngine | Нагрузка, деградация, bottleneck, линтер, трассируемость | [`TacticalGameEngine/lab5/demo_guide.md`](TacticalGameEngine/lab5/demo_guide.md) |

Дополнительно:

- краткий указатель доказательств ЛР5 — [`TacticalGameEngine/lab5_guise.md`](TacticalGameEngine/lab5_guise.md);
- полный отчёт ЛР5 — [`TacticalGameEngine/lab5/REPORT.md`](TacticalGameEngine/lab5/REPORT.md);
- полный отчёт ЛР4 — [`OptimusPrime/IGI/LR5/lab4/REPORT.md`](OptimusPrime/IGI/LR5/lab4/REPORT.md).

## 3. TacticalGameEngine

Локальное TUI-приложение на C++20/FTXUI: карта, юниты, предметы, JSON-сохранение и пошаговый runtime. Без GPU, сети и СУБД.

**Сборка и запуск:**

```bash
cd TacticalGameEngine
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
./build/TacticalGameEngine/TacticalGameEngine
```

**Тесты:**

```bash
cd TacticalGameEngine
cmake --build build -j
ctest --test-dir build --output-on-failure
```

**ЛР5 — нагрузочное тестирование:**

```bash
cd TacticalGameEngine
bash lab5/scripts/build_session_server.sh
python3 -m venv lab5/.venv
lab5/.venv/bin/pip install -r lab5/requirements.txt
bash lab5/scripts/run_load_tests.sh
```

Результаты — `lab5/results/`, отчёт — `lab5/REPORT.md`, гид — `lab5/demo_guide.md`.

## 4. OptimusPrime

Django-сайт `OptimusPrime/IGI/LR5` и артефакты тестирования в `lab4/`. Код приложения в ЛР4 не менялся; UI-тесты используют тестовую БД Django, API/security — изолированную копию `lab4/db/api_test.sqlite3`.

**Подготовка окружения и запуск ЛР4:**

```bash
cd OptimusPrime/IGI/LR5
../../venv/bin/python -m pip install -r requirements.txt
```

Далее — по шагам в [`lab4/README.md`](OptimusPrime/IGI/LR5/lab4/README.md) и [`lab4/demo_guide.md`](OptimusPrime/IGI/LR5/lab4/demo_guide.md).

## 5. Что показывать на защите

- **ЛР3:** `TacticalGameEngine/docs/test_plan.md`, `checklist.md`, `test_cases.md`, `execution_results.md`, `TacticalGameEngine/evidence/2026-11-15/`.
- **ЛР4:** `OptimusPrime/IGI/LR5/lab4/REPORT.md`, `reports/ui-matrix.md`, `reports/security-report.md`, `postman/collection.json`, скриншоты в `lab4/screenshots/`.
- **ЛР5:** `TacticalGameEngine/lab5/REPORT.md`, `results/summary.md`, `results/degradation.json`, графики `results/*.png`, `static-analysis/fixes.md`, `traceability/traceability.md`.

## 6. Ограничения

- ЛР4 и ЛР5 выполнялись на Linux; Windows/macOS не проверялись.
- Результаты нагрузки зависят от хоста и не переносятся на другую машину без повторного прогона.
- В ЛР5 эмулируются модельные операции и реальный рендер, а не PTY-нажатия; UX-дефекты нагрузкой не проверяются.
- В ЛР4 6 UI-тестов падают из-за дефектов приложения; это зафиксированный результат, а не зелёный прогон.
