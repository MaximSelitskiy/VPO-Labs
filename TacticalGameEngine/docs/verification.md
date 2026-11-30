# Верификация требований

> **Статус документа:** исторический отчёт предыдущей итерации. Актуальные план, чек-лист, тест-кейсы, результаты и дефекты — в [`docs/test_plan.md`](test_plan.md), [`docs/checklist.md`](checklist.md), [`docs/test_cases.md`](test_cases.md), [`docs/execution_results.md`](execution_results.md) и [`ISSUES.md`](../ISSUES.md). Указанные ниже 73 требования и старые ID тест-кейсов не использовать как текущий источник статусов.

## Способы проверки

- **A** — автоматизированный тест: GoogleTest/CTest, 16 кейсов.
- **M** — ручная проверка/демонстрация: TUI, CLI, сценарий.
- **I** — инспекция: код, логи, конфигурация, документация.

**Результаты:** `OK` — подтверждено; `FAIL` — расхождение; `ЧАСТИЧНО` — часть критериев не выполнена; `НЕ ПРОВЕРЕНО` — нет воспроизводимого доказательства.

Всего: **73 требования**; `OK` — 27, `FAIL` — 30, `ЧАСТИЧНО` — 12, `НЕ ПРОВЕРЕНО` — 4.

## 1. Бизнес-требования

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| BR-01 | M/A | Сценарии `ProjectScenario`, `AppLifecycleScenario`; ручной проход Create → Place → Save → Load → Runtime | ЧАСТИЧНО: сохранение/загрузка с дефектами |
| BR-02 | I/M | CMake-зависимости: FTXUI, nlohmann/json, stduuid; запуск без GPU и БД | OK |
| BR-03 | M/A | Проверка целей G1–G4; G5 — безопасный выход | ЧАСТИЧНО: ISSUE-001, ISSUE-007, ISSUE-008 |
| BR-04 | I | Нет авторизации, сетевого сервера и внешней БД; локальные JSON-файлы | OK |
| BR-05 | M/A | Сквозной сценарий: карта, юниты, предметы, save/load, runtime, exit | FAIL: ISSUE-001, ISSUE-007, ISSUE-008, ISSUE-009 |
| BR-06 | I | В коде нет боя, ИИ, pathfinding, сети, нескольких проектов, undo/redo | OK |
| BR-07 | I/M | C++20, FTXUI, nlohmann/json, stduuid, CMake; сборка на Linux | ЧАСТИЧНО: Windows/macOS не проверялись |

## 2. Пользовательские требования

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| UR-01 | M | `TC-UNI-01`: Create Unit, юнит появляется в пуле | OK |
| UR-02 | M | `TC-UNI-02`: Create Item, предмет появляется в пуле | OK |
| UR-03 | M/I | `TC-MAP-02` (валидный resize), `TC-MAP-03`, `TC-MAP-04` | FAIL: ISSUE-003, ISSUE-004 |
| UR-04 | A/M | `MapTest`, `ProjectPlacementTest`, `TC-UNI-03` | OK: валидация и размещение работают |
| UR-05 | M/A | `TC-UNI-06` (юнит в пуле), `TC-UNI-07` (юнит в мире) | ЧАСТИЧНО: получатель в мире не найден |
| UR-06 | M/I | `TC-SER-02`, `TC-SER-06` | FAIL: ISSUE-007, ISSUE-009 |
| UR-07 | A/M | `TC-SER-01`, `TC-SER-05` | FAIL: ISSUE-008 |
| UR-08 | A/M | `TC-ST-02`; `TC-UNI-04` для видимости юнитов | FAIL: ISSUE-002 |
| UR-09 | M/I | `TC-ST-03`: Exit App и завершение процесса | FAIL: ISSUE-001 |

## 3. Функциональные требования

### 3.1. Редактор и ввод

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-ED-01 | I/M | Девять пунктов меню и их порядок в `menu-components` | OK |
| FR-ED-02 | I/M | Навигация `↑/↓`, `Enter`, подсветка выбранного пункта | OK |
| FR-ED-03 | I/M | `Esc` в главном меню; проверка ветки `Event::Escape` | FAIL: ISSUE-006 |
| FR-ED-04 | I/M | Ввод `q`/`Q` в текстовых полях диалогов | FAIL: ISSUE-005 |
| FR-ED-05 | I/M | `TC-UNI-08`: пустое имя; проверка trim и лимита 64 | FAIL: пустой ввод игнорируется без ошибки |
| FR-ED-06 | I | Ветки отмены диалогов и запись `INFO` | ЧАСТИЧНО: отдельных прогонов нет |
| FR-ED-07 | A/I | Каталоги типов и их сохранение/загрузка; `TC-SER-05` | FAIL: ISSUE-008 |
| FR-ED-08 | M/A | `TC-UNI-01`: ровно один `Unit`, UUID, пул | OK |
| FR-ED-09 | M/A | `TC-UNI-02`: ровно один `Item`, UUID, пул | OK |

### 3.2. Карта

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-MAP-01 | M | `TC-MAP-01`: стартовая карта `Deafult Map` 10×10 | OK |
| FR-MAP-02 | M/I | `TC-MAP-03`: `0`, `201`, `2abc`, пустое значение | FAIL: ISSUE-003 |
| FR-MAP-03 | M/I | `TC-MAP-04`: resize при юните в (10,10) | FAIL: ISSUE-004 |

### 3.3. Юниты и размещение

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-UNI-01 | A/M | `TC-UNI-01`, `TC-UNI-03`; UUID и нахождение ровно в одном контейнере | OK |
| FR-UNI-02 | I/M | Пустой пул и выбор юнита в `Place Unit` | OK |
| FR-UNI-03 | A | `MapTest`, `ProjectPlacementTest.RejectsUnknownUnitAndOutOfBoundsCoordinates` | OK |
| FR-UNI-04 | I/M | `TC-UNI-04`: (1,1) и (W,H), рендер 0-based | FAIL: ISSUE-002 |
| FR-UNI-05 | A | `ProjectPlacementTest.MovesUnitToWorldAndRejectsOccupiedCell` | OK |
| FR-UNI-06 | A/I | `ProjectPlacementTest.MovesUnitToWorld...`; проверка INFO | ЧАСТИЧНО: атомарность проверена, INFO не проверялся |

### 3.4. Предметы и инвентарь

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-INV-01 | M/I | `TC-UNI-07`: получатели из пула и мира; пустые наборы | FAIL: получатели только из `unit_pool` |
| FR-INV-02 | M/A | `TC-UNI-06`: перенос предмета с сохранением UUID | OK |
| FR-INV-03 | I | `std::vector` без лимита; сценарий 100 предметов не прогонялся | НЕ ПРОВЕРЕНО |
| FR-INV-04 | A | `JsonProjectRepositoryTest.SaveLoadRoundTrip...`: инвентарь и UUID | ЧАСТИЧНО: проверен 1 предмет, не 100 |

### 3.5. Сохранение и загрузка

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-SER-01 | I/M | Диалог Save, расширение `.json`, пустое имя | ЧАСТИЧНО: пустое имя игнорируется без ошибки |
| FR-SER-02 | I/M | `TC-SER-06`: `../evil`, `/tmp/evil`, `a/b` | FAIL: ISSUE-009 |
| FR-SER-03 | I/A | `TC-SER-04`: полная модель и пустые массивы | FAIL: пустые коллекции не сериализуются |
| FR-SER-04 | I/M | `TC-SER-02`: ошибка записи и ложный успех | FAIL: ISSUE-007 |
| FR-SER-05 | A/M | `TC-SER-01`: round-trip проекта | FAIL: ISSUE-008 |
| FR-SER-06 | A/I | `TC-SER-03`: отсутствующий и битый JSON | OK |
| FR-SER-07 | A/I | `TC-SER-05`: `map.id`, id предметов, каталоги, `items_in_world` | FAIL: ISSUE-008 |
| FR-SER-08 | I | `TC-SER-07`: замена `EditorState` после загрузки | OK |

### 3.6. Runtime

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-RT-01 | A | `AppLifecycleScenario.EditorRuntimeEditorPreservesProject` | OK |
| FR-RT-02 | M/I | `TC-UNI-04`: карта, юниты, HUD | FAIL: ISSUE-002 |
| FR-RT-03 | I | Проверка счётчика хода и обработки `Enter` в `GameEngine`/presenter | FAIL: счётчик хода отсутствует |
| FR-RT-04 | M/A | `TC-ST-02`, `TC-ST-04`: `q` возвращает в Editor | OK |
| FR-RT-05 | A/I | `TC-ST-05`: завершение презентера и возврат в Editor | OK |

### 3.7. Состояния

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-ST-01 | I | `TC-ST-06`: недопустимый переход Runtime → Exit | FAIL: ISSUE-001 |
| FR-ST-02 | M/I | `TC-ST-03`: Exit App, код 0, завершение ≤1 с | FAIL: ISSUE-001 |
| FR-ST-03 | M | `TC-ST-01`: `saves/`, `logs/app.log`, `project_moon`, Editor | OK |
| FR-ST-04 | I | Проверка busy-loop в `StateManager::update()` | FAIL: ISSUE-001 |

### 3.8. Логирование

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| FR-LOG-01 | I | Формат `[YYYY-MM-DD HH:MM:SS] [LEVEL] message` в `LoggerFile` | OK |
| FR-LOG-02 | I/M | `INFO` в файл, `WARN`/`ERROR` через модальное окно | OK |
| FR-LOG-03 | I | `LoggerFTXUI::showAlert` создаёт вложенный `ScreenInteractive::Fullscreen` | FAIL: вложенный Fullscreen |

## 4. Нефункциональные требования

| ID | Способ | Как проверяется | Результат |
|---|---|---|---|
| NFR-PERF-01 | M | Замер старта до меню | НЕ ПРОВЕРЕНО |
| NFR-PERF-02 | M/A | Замер отклика на карте 100×100 и 200 юнитах | НЕ ПРОВЕРЕНО |
| NFR-PERF-03 | M/A | Замер runtime 100×100 / 500 юнитов и RSS | НЕ ПРОВЕРЕНО |
| NFR-ARCH-01 | I | `engine_core` линкует только stduuid; нет FTXUI/json/filesystem | OK |
| NFR-ARCH-02 | I | Направление зависимостей; композиция в `main`/`StateManager` | ЧАСТИЧНО: композиция есть в `StateManager` |
| NFR-MAINT-01 | I | Флаги `-Wall -Wextra`, опечатки `Deafult`/`errror`, мёртвые заглушки | FAIL: флаги не заданы, опечатки есть |
| NFR-REL-01 | A/M | `TC-SER-03`: отсутствующие и битые файлы; негативные unit-тесты | OK |
| NFR-REL-02 | I/A | Атомарность сохранения и ошибка записи | FAIL: ISSUE-007 |
| NFR-REL-03 | I/M | Exit, освобождение ресурсов, восстановление терминала | FAIL: ISSUE-001 |
| NFR-LOG-01 | I | Timestamp, level и context в `logs/app.log` | OK |
| NFR-LOG-02 | I | Ротация логов: ≤10 МБ, до 5 архивов | FAIL: ротация не реализована |
| NFR-UX-01 | M | Работа в терминале 80×24, клавиатурное управление | ЧАСТИЧНО: часть диалогов проверена вручную |
| NFR-PORT-01 | I/M | Сборка и запуск на Linux, macOS, Windows | ЧАСТИЧНО: проверен только Linux |
| NFR-TEST-01 | A/I | 16/16 GoogleTest, покрытие 80.5% (Core 95.3%), CI | ЧАСТИЧНО: CI отсутствует |
| NFR-SEC-01 | I/M | Пути внутри `saves/`, запрет traversal и абсолютных путей | FAIL: ISSUE-009 |
