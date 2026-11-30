# Lab5 guide / указатель доказательств

Подробный демонстрационный гид к защите: [`lab5/demo_guide.md`](lab5/demo_guide.md).  
Полный отчёт: [`lab5/REPORT.md`](lab5/REPORT.md).

Этот файл — быстрый указатель: где лежит доказательство по каждому пункту lab5.

| Пункт lab5 | Доказательство |
|---|---|
| План нагрузочного тестирования | `lab5/docs/load_test_plan.md` |
| Цели на основе NFR | `lab5/docs/load_test_plan.md`, раздел 1; `lab5/REPORT.md`, раздел 2 |
| Профиль нагрузки | `lab5/docs/load_test_plan.md`, раздел 3; `lab5/results/<stage>/stage.json` |
| Baseline → load → stress → recovery | `lab5/results/summary.csv`; стадии `baseline_1u`, `load_10u`, `stress_*`, `recovery_1u` |
| Нагрузочный тест | `lab5/results/stress_*/`; `lab5/loadtest/locustfile.py` |
| Стресс-тест | `lab5/results/stress_10u` … `stress_100u`; `lab5/results/degradation.json` |
| Критерии ошибок и задержки | `lab5/docs/load_test_plan.md`, раздел 3.3; `lab5/REPORT.md`, раздел 1 |
| Пользователи и throughput | `lab5/results/summary.csv`; `lab5/results/throughput_errors_vs_users.png` |
| Доля ошибок | `lab5/results/summary.csv`, колонка `error_rate_pct` (0,00% на всех стадиях) |
| График времени отклика | `lab5/results/response_time_vs_users.png` |
| Точка деградации | `lab5/results/degradation.json` |
| Гипотеза о bottleneck | `lab5/REPORT.md`, раздел 7; `lab5/results/render_p95_vs_users.png` |
| Восстановление | `lab5/results/recovery_1u/`; `lab5/REPORT.md`, раздел 8 |
| 500 юнитов (NFR-PERF-03) | `lab5/results/probe_500_1u/`, `lab5/results/probe_500_10u/` |
| Линтер: запуск | `lab5/static-analysis/run_static_analysis.sh` |
| Линтер: до/после | `lab5/static-analysis/clang-tidy-before.txt`, `clang-tidy.txt` |
| Линтер: объяснение и исправления | `lab5/static-analysis/fixes.md` |
| Матрица трассируемости | `lab5/traceability/traceability.md`, `traceability.csv` |
| Покрытие требований | `lab5/traceability/coverage.json` |
| Непокрытые требования | `lab5/traceability/traceability.md`, раздел 2 (`NFR-LOG-02`, `NFR-UX-01`, `NFR-PORT-01`) |
| Тесты без требований | `lab5/traceability/coverage.json`, `orphan_test_cases: []` |
| Требования с наибольшим риском | `lab5/traceability/coverage.json`, `top_risk_requirements` (`FR-ED-03`) |
| Воспроизведение | `lab5/REPORT.md`, раздел 12; `lab5/scripts/run_load_tests.sh` |

## Быстрая проверка

```bash
cd TacticalGameEngine

# 1. Результаты
cat lab5/results/degradation.json
column -s, -t lab5/results/summary.csv | cut -c1-220

# 2. Графики
ls -1 lab5/results/*.png

# 3. Линтер
bash lab5/static-analysis/run_static_analysis.sh

# 4. Трассируемость
python3 lab5/traceability/build_matrix.py

# 5. Тесты
ctest --test-dir build --output-on-failure
```

## Главные числа

- 0 ошибок на 257 770 запросов;
- целевая нагрузка 10 пользователей: p95 30 мс;
- первая операционная деградация: 60 пользователей, `render` p95 130 мс;
- агрегированный p95 > 100 мс: 80 пользователей (120 мс);
- пик throughput: 1 847,79 req/s при 100 пользователях, CPU 97,4%;
- восстановление: p95 29 мс против baseline 30 мс;
- 500 юнитов: `render` p95 44–45 мс, ~10,5 МБ RSS на сессию;
- статический анализ: 0 предупреждений компилятора, 74 → 3 уникальные диагностики clang-tidy;
- трассируемость: 70/73 требований со свидетельствами (95,9%), 0 тестов без требований.
