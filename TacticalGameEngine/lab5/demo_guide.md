# Демонстрационный гид к защите ЛР5

**Проект:** TacticalGameEngine — локальное TUI-приложение на C++20/FTXUI.  
**Артефакты:** каталог `lab5/`.  
**Рабочий каталог:** `TacticalGameEngine/`.  
**Главные документы:** `lab5/REPORT.md`, `lab5/docs/load_test_plan.md`, `lab5/results/summary.md`, `lab5/traceability/traceability.md`, `lab5/static-analysis/fixes.md`.

---

## 1. Цель и критерии

**Файл:** `lab5/docs/load_test_plan.md`, разделы 1 и 3.3.

```bash
grep -n '^## \|^### ' lab5/docs/load_test_plan.md
sed -n '1,25p' lab5/docs/load_test_plan.md
```

**Ожидаемый результат:** таблица проверяемых NFR и критериев:

- `NFR-PERF-01` — старт p95 ≤ 2000 мс;
- `NFR-PERF-02` — p95 каждой интерактивной операции ≤ 100 мс;
- `NFR-PERF-03` — кадр 500 юнитов p95 ≤ 200 мс, RSS ≤ 256 МБ;
- `NFR-REL-01` — некорректный ввод/JSON не роняет сессию;
- `NFR-SEC-01` — path traversal не выходит за `saves/`.

**Что сказать:** приложение локальное, без HTTP API и БД, поэтому проверяется не «сервер под запросами», а несколько одновременных живых сессий приложения.

---

## 2. Почему Locust и как устроен стенд

**Файлы:** `lab5/loadtest/session_server.cpp`, `lab5/loadtest/locustfile.py`, `lab5/docs/load_test_plan.md` (раздел 2).

```bash
sed -n '1,60p' lab5/loadtest/locustfile.py
grep -n 'class Session\|handleRequest\|cmd ==' lab5/loadtest/session_server.cpp | head -30
```

**Ожидаемый результат:**

- Locust — простой в установке инструмент с CSV и p50/p95/p99;
- один виртуальный пользователь = один процесс `session_server`;
- внутри — реальные `Project`, `JsonProjectRepository` и построение FTXUI DOM;
- команды идут JSON-строками через pipe; это единственная непроизводственная часть.

**Что сказать:** мы не эмулируем нажатия клавиш в PTY, но выполняем тот же модельный, репозиторный и рендер-код. Поэтому задержки и CPU-профиль близки к реальной сессии; UX-дефекты (Esc, `q`, модальные окна) этим стендом не проверяются.

---

## 3. Профиль нагрузки

**Файл:** `lab5/docs/load_test_plan.md`, раздел 3.2; фактические параметры — `lab5/results/<stage>/stage.json`.

```bash
sed -n '/### 3.2/,/### 3.3/p' lab5/docs/load_test_plan.md
cat lab5/results/stress_60u/stage.json
```

**Ожидаемый результат:**

- 12 стадий: baseline 1 пользователь/30 с, load 10/45 с, stress 10→100/25 с, recovery 1/20 с, probe 500 юнитов на 1 и 10 пользователях;
- карта 100×100, 200 юнитов (150 размещены), 100 предметов;
- для probe — 500 юнитов (400 размещены);
- паузы: 0,2–0,8 с в baseline/load/recovery/probe, 0–0,02 с в stress.

**Что сказать:** профиль покрывает базовую линию, целевую нагрузку, стресс до насыщения, восстановление и отдельную проверку 500 юнитов.

---

## 4. Результаты и графики

**Файлы:** `lab5/results/summary.csv`, `lab5/results/summary.md`, `lab5/results/*.png`.

```bash
column -s, -t lab5/results/summary.csv | cut -c1-220
ls -1 lab5/results/*.png
```

**Ожидаемый результат — ключевые строки:**

| Стадия | p95, мс | render p95, мс | req/s | Ошибки | CPU |
|---|---:|---:|---:|---:|---:|
| baseline_1u | 30 | 34 | 1,90 | 0% | 3,9% |
| load_10u | 30 | 34 | 20,38 | 0% | 4,7% |
| stress_60u | 95 | 130 | 1 789,68 | 0% | 97,7% |
| stress_80u | 120 | 170 | 1 821,05 | 0% | 97,5% |
| stress_100u | 130 | 190 | 1 847,79 | 0% | 97,4% |
| recovery_1u | 29 | 30 | 1,96 | 0% | 3,9% |
| probe_500_1u | 40 | 44 | 2,09 | 0% | 4,7% |
| probe_500_10u | 41 | 45 | 20,54 | 0% | 6,0% |

**График для показа:** `lab5/results/response_time_vs_users.png` — p50/p95/p99 и лимит 100 мс.  
**Дополнительно:** `render_p95_vs_users.png` — видно, что рендер деградирует первым; `throughput_errors_vs_users.png` — плато throughput и нулевые ошибки; `resources_vs_users.png` — CPU и RSS.

**Что сказать:** до 10 пользователей приложение работает как в baseline; дальше latency растёт, но ошибок нет. На 60 пользователях throughput уже почти на плато, а рендер выходит за 100 мс.

---

## 5. Точка деградации

**Файл:** `lab5/results/degradation.json`.

```bash
cat lab5/results/degradation.json
```

**Ожидаемый результат:**

```json
{
  "first_degraded_stage": "stress_80u",
  "degradation_users": 80,
  "reason": "aggregate p95 120.0 ms > 100 ms",
  "first_degraded_operation_stage": "stress_60u",
  "degradation_operation_users": 60,
  "operation_reason": "render p95 130.0 ms > 100 ms",
  "throughput_plateau_start_stage": "stress_60u",
  "throughput_peak_rps": 1847.79
}
```

**Что сказать:** есть две точки. Формально по агрегированному p95 — 80 пользователей. Но агрегат «размывает» рендер, потому что тот составляет ~1/6 запросов. По операциям деградация наступает раньше — на 60 пользователях, и виноват именно `render`. Это честнее, чем показывать только 80.

---

## 6. Узкое место

**Файл:** `lab5/REPORT.md`, раздел 7; код — `TacticalGameEngine/src/adapters/runtime_ui/game-terminal-presenter.cpp`.

```bash
sed -n '/## 7. Гипотеза/,/## 8./p' lab5/REPORT.md
sed -n '10,60p' TacticalGameEngine/src/adapters/runtime_ui/game-terminal-presenter.cpp
```

**Ожидаемый результат — обоснование:**

- CPU 97–98% на 60–100 пользователях, максимум 99,9%;
- throughput почти не растёт: 1 789,68 → 1 821,05 → 1 847,79 req/s;
- `render` p95 растёт первым: 31 → 71 → 130 → 170 → 190 мс;
- в презентере `W × H` клеток, для каждой — проход по всем юнитам мира, итого `O(W·H·U)`, плюс 10 000 FTXUI-элементов на кадр;
- диск не лимит: 20–24 МБ записи за стадию, `save` p95 34 мс при 100 пользователях;
- память линейна: ~10,5 МБ на сессию, recovery возвращается к 10,6 МБ.

**Что сказать:** это CPU-bound, а не I/O-bound. Оптимизировать нужно кэш сетки и индекс `позиция → юнит`, а не JSON или файловую систему.

**Возможный вопрос:** «Почему не БД?» — её нет; гипотеза о БД/индексах/пуле соединений проверена как отсутствующая.

---

## 7. Восстановление и 500 юнитов

**Файлы:** `lab5/results/recovery_1u/`, `lab5/results/probe_500_1u/`, `lab5/results/probe_500_10u/`.

```bash
for s in recovery_1u probe_500_1u probe_500_10u; do
  echo "== $s"
  grep -E 'session,(render|startup)' "lab5/results/$s/stats_stats.csv"
done
```

**Ожидаемый результат:**

- recovery: `render` p95 30 мс, `startup` p95 19 мс, p95 29 мс — в пределах ±20% от baseline;
- probe 500 / 1 пользователь: `render` p95 44 мс;
- probe 500 / 10 пользователей: `render` p95 45 мс;
- RSS ~10,1–10,5 МБ на сессию, то есть ниже 256 МБ.

**Что сказать:** после стресса состояние восстанавливается, ресурсы освобождаются. 500 юнитов укладываются в критерии с большим запасом; рост с 150 до 500 юнитов почти не виден, потому что доминирует построение 10 000 клеток, а не сканирование юнитов.

---

## 8. Ошибки и негативные проверки

**Файлы:** `lab5/results/summary.csv`, `lab5/loadtest/session_server.cpp`.

```bash
awk -F, 'NR==1 || $7!="0.0"' lab5/results/summary.csv
grep -n 'negative_place\|expected_rejection' lab5/loadtest/session_server.cpp
```

**Ожидаемый результат:** в `summary.csv` нет строк с ненулевым `error_rate_pct`; `negative_place` возвращает `expected_rejection=true` для координат (0,0). Это проверка валидации, а не ошибка клиента.

**Что сказать:** 0 ошибок на 257 770 запросов. Адаптер также отвечает `ok=false` на неизвестную команду и битый JSON, не завершая процесс.

---

## 9. Статический анализ

**Файлы:** `lab5/static-analysis/fixes.md`, `clang-tidy.txt`, `clang-tidy-before.txt`, `compiler-warnings.txt`.

```bash
bash lab5/static-analysis/run_static_analysis.sh
cat lab5/static-analysis/compiler-warnings.txt
grep -c 'warning:' lab5/static-analysis/clang-tidy-before.txt
grep -c 'warning:' lab5/static-analysis/clang-tidy.txt
```

**Ожидаемый результат:**

- компилятор: `clean: no warnings` (0 предупреждений `-Wall -Wextra -Wpedantic`);
- clang-tidy до: 146 сырых / 74 уникальных;
- после: 9 сырых / 3 уникальных;
- оставшиеся 3 — `bugprone-easily-swappable-parameters` для `Map(name, width, height)` и двух внутренних функций адаптера; описаны в `fixes.md`.

**Что сказать:** исправлены реальные дефекты: 3 `use-after-move`, 12 unchecked optional, 4 narrowing `int → short`, 1 exception escape. Оставшиеся — эвристика, подавлять её через `NOLINT` мы не стали.

---

## 10. Трассируемость

**Файлы:** `lab5/traceability/traceability.md`, `traceability.csv`, `coverage.json`, генератор `build_matrix.py`.

```bash
python3 lab5/traceability/build_matrix.py
sed -n '1,45p' lab5/traceability/traceability.md
```

**Ожидаемый результат:**

- 73 требования: BR 7, UR 9, FR 42, NFR 15;
- 38 тест-кейсов, 15 дефектов;
- прямое покрытие тест-кейсами: 42/73 = 57,5%, FR — 42/42 = 100%;
- прямое покрытие lab5: 9; косвенное: 19; любое свидетельство: 70/73 = 95,9%;
- без свидетельств: `NFR-LOG-02`, `NFR-UX-01`, `NFR-PORT-01`;
- тестов без требований — 0, неизвестных ссылок — 0;
- наибольший риск — `FR-ED-03` (8 баллов: `ISSUE-001`, `ISSUE-006`, `TC-APP-02:FAIL`).

**Что сказать:** матрица показывает не только покрытие, но и риск. Три непокрытых NFR — ограничения: ротация логов не реализована, сценарий 80×24 с прокруткой не проверялся, выполнена только Linux-сборка.

---

## 11. Как воспроизвести

```bash
cd TacticalGameEngine
bash lab5/scripts/build_session_server.sh
python3 -m venv lab5/.venv
lab5/.venv/bin/pip install -r lab5/requirements.txt
bash lab5/scripts/run_load_tests.sh
```

Полный прогон — 12 стадий, около 6 минут. Результаты: `lab5/results/<stage>/`; сводка и графики пересобираются автоматически.

---

## 12. Карта артефактов

| Что | Где |
|---|---|
| План, профиль, критерии, ограничения | `lab5/docs/load_test_plan.md` |
| Полный отчёт | `lab5/REPORT.md` |
| Сводка результатов | `lab5/results/summary.md`, `summary.csv` |
| Пер-операционные метрики | `lab5/results/per_operation.csv` |
| Точка деградации | `lab5/results/degradation.json` |
| График времени отклика | `lab5/results/response_time_vs_users.png` |
| График рендера | `lab5/results/render_p95_vs_users.png` |
| Throughput и ошибки | `lab5/results/throughput_errors_vs_users.png` |
| Ресурсы | `lab5/results/resources_vs_users.png` |
| Статический анализ | `lab5/static-analysis/fixes.md` |
| Трассируемость | `lab5/traceability/traceability.md` |
| Адаптер сессии | `lab5/loadtest/session_server.cpp` |
| Locust-сценарий | `lab5/loadtest/locustfile.py` |
| Запуск кампании | `lab5/scripts/run_load_tests.sh` |
