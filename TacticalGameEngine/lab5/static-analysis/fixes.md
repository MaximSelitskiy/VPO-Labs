# Статический анализ lab5: нарушения и исправления

## 1. Что запускалось

Скрипт: `lab5/static-analysis/run_static_analysis.sh`.

| Инструмент | Команда/набор | Отчёт |
|---|---|---|
| GCC | `-std=c++20 -O2 -DNDEBUG -Wall -Wextra -Wpedantic -fsyntax-only` | `compiler-warnings.txt` |
| clang-tidy | `bugprone-*`, `performance-*`, `clang-analyzer-*`, `modernize-use-*`, `readability-*` | `clang-tidy.txt` |

Проверялись 7 единиц трансляции приложения и адаптер `lab5/loadtest/session_server.cpp`. Заголовки `TacticalGameEngine/src/` включены в `--header-filter`, поэтому нарушения в них тоже видны.

## 2. Результат до и после

| Метрика | До исправлений | После исправлений |
|---|---:|---:|
| Предупреждения компилятора | 0 | 0 |
| Сырые диагностики clang-tidy | 146 | 9 |
| Уникальные диагностики после дедупликации | 74 | 3 |
| Уникальные категории | 14 | 1 |
| Ошибки компиляции | 0 | 0 |
| `ctest` | 16/16 PASS | 16/16 PASS |

Дедупликация нужна потому, что один и тот же заголовок (`map.h`, `project.h`, `IEditorAction.h`) включается в несколько единиц трансляции и даёт одинаковые строки с разными относительными путями. Сырые 146 строк — это 74 уникальные проблемы.

## 3. Исправленные нарушения

### 3.1. Реальные дефекты

| Категория | Кол-во | Что сделано |
|---|---:|---|
| `bugprone-use-after-move` | 3 | В `LoadProjectAction`, `SaveProjectAction`, `RunSimulationAction` перемещение базового `IEditorAction` заменено на явное `logger_ = std::move(other.logger_)`; обращения к `other.repo_`/`other.on_*` больше не идут после перемещения объекта. Заодно `ExitAppAction::operator=` теперь переносит `logger_`, а не оставляет старый указатель. |
| `bugprone-unchecked-optional-access` | 12 | `Unit::getPosition()` проверяется на наличие перед `->x/->y` в `game-terminal-presenter.cpp`, `json_project_repository.cpp` и `session_server.cpp`. `isPlaced()` больше не считается доказательством для анализатора. |
| `bugprone-narrowing-conversions` | 4 | Загрузка JSON проверяет `int -> short` для размеров карты и координат юнитов через `checkedShort()`; значение вне диапазона `short` отклоняется с `runtime_error`, а не усекается молча. |
| `bugprone-exception-escape` | 1 | Тело `main()` адаптера обёрнуто в `try/catch`: ошибка файловой системы или конструктора сессии печатается и возвращает код 1 вместо `std::terminate`. |
| `performance-move-const-arg` | 2 | Убран `std::move` у `const std::string save_folder_`: перемещение константы всё равно не работало. |

### 3.2. Производительность и современный C++

| Категория | Кол-во | Что сделано |
|---|---:|---|
| `performance-unnecessary-value-param` | 33 | Параметры конструкторов (`logger`, `repo`, `on_*`) перемещаются в члены; `Event` в лямбдах принимается по `const Event &`; `Project::addUnitType/addItemType` принимают `const std::string &`; `StateManager` принимает `shared_ptr` по константной ссылке. |
| `performance-noexcept-move-constructor` | 3 | `IEditorAction` и `MenuComponents` помечены `noexcept` для move-операций. |
| `performance-avoid-endl` | 4 | `std::endl` заменён на `'\n'` в консольном и файловом логгере; лишний flush на каждую строку убран. |
| `performance-inefficient-vector-operation` | 3 | Добавлен `reserve()` перед `push_back` в цикле (`MenuComponents::update`, `PlaceItemAction`). |
| `modernize-use-auto` | 2 | `static_cast`-инициализации переведены на `auto`. |
| `readability-qualified-auto` | 2 | Ссылки на карту и юнитов в презентере сделаны `const auto &`. |
| `modernize-use-override` | 1 | Деструктор `PlaceUnitAction` помечен `override`. |
| `performance-enum-size` | 1 | `AppState` получил базовый тип `std::uint8_t`. |

## 4. Оставшиеся 3 уникальные диагностики

Все три — `bugprone-easily-swappable-parameters`. Это предупреждение о том, что два соседних параметра одного типа можно случайно перепутать.

| Место | Параметры | Решение |
|---|---|---|
| `core/models/map.h:25` | `Map(std::string name, short width, short height)` | Оставлено: публичный конструктор доменной модели, порядок `width/height` зафиксирован во всех вызовах и тестах. Введение отдельного типа `MapSize` — изменение API вне объёма lab5. |
| `lab5/loadtest/session_server.cpp:52` | `Session(int map_w, int map_h, int units, int items, int world_units)` | Оставлено: внутренний конструктор адаптера, значения приходят из именованных переменных `main()`. |
| `lab5/loadtest/session_server.cpp:122` | `placeNextFreeCell(int &x, int &y)` | Оставлено: внутренняя функция адаптера, обе координаты обновляются парой. |

Почему это не блокирует lab5:

- предупреждение не является дефектом само по себе — это эвристика на риск случайной перестановки;
- все вызовы проходят через именованные аргументы или переменные с осмысленными именами;
- компилятор и `clang-analyzer-*` не находят здесь ошибок;
- подавление через `NOLINT` спрятало бы сигнал, поэтому диагностика оставлена видимой и описана здесь.

## 5. Воспроизведение

```bash
cd TacticalGameEngine
bash lab5/static-analysis/run_static_analysis.sh
```

Ожидаемый вывод:

```text
[1/2] compiler warnings (-Wall -Wextra -Wpedantic)
  clean: no warnings
[2/2] clang-tidy
  diagnostics: 9
```

Проверка тестов после правок:

```bash
cmake --build build -j
ctest --test-dir build --output-on-failure
```

Ожидаемо: `100% tests passed, 0 tests failed out of 1` (внутри `tge_tests` — 16 GoogleTest-кейсов).

## 6. Связь с требованиями

| Требование | Как подтверждается |
|---|---|
| NFR-MAINT-01 | 0 предупреждений `-Wall -Wextra -Wpedantic`; 74 → 3 уникальные диагностики clang-tidy; оставшиеся объяснены |
| NFR-REL-01 | Проверки optional и диапазонов `short` убирают неопределённое поведение при битом JSON |
| NFR-PERF-02 | Убраны лишние копии `Event`, `shared_ptr`, `std::function`, `std::endl`; добавлены `reserve` и `noexcept` |
| NFR-ARCH-01 | Заголовки ядра не тянут FTXUI/JSON; анализ проводился по слоям `core` → `adapters` → `infrastructure` |
