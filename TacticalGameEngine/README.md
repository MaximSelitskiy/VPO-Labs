# Tactical Game Engine

**TUI-based tactical game editor & runtime**

Кроссплатформенный тактический движок с терминальным интерфейсом: редактор карты, юнитов и предметов, инвентарь, JSON-сохранение и пошаговый просмотр/симуляция в одном приложении — без GPU, графики и отдельной СУБД.

## 1. Назначение и границы ![](docs/images/image_state.png)

Приложение предназначено для быстрого прототипирования тактических сценариев в терминале: пользователь создает карту, добавляет юнитов и предметы, размещает юнитов по координатам, выдает инвентарь, сохраняет проект в JSON и запускает его просмотр в runtime. Подходит для SSH, CI-контейнеров и машин без графической оболочки.

**Входит в MVP:** одна карта, пул и мир юнитов/предметов, инвентарь, JSON-персистентность, файловые логи, состояния `Editor` / `Runtime` / `Exit`.

**Не входит:** графика, спрайты, звук, сеть, многопользовательский режим, боевая система, ИИ, pathfinding, тайлы, туман войны, несколько проектов, undo/redo, СУБД.

## 2. Возможности

В главном меню зарегистрированы девять действий:

| № | Пункт меню | Класс | Действие |
|---|---|---|---|
| 1 | `Create Unit` | `CreateUnitTypeAction` | Создает экземпляр юнита (`ENEMY`/`FRIEND`) в пуле |
| 2 | `Manage Inventory(Create Item)` | `CreateItemTypeAction` | Создает экземпляр предмета (`WEAPON`/`POTION`) в пуле |
| 3 | `Resize Map` | `ResizeMapAction` | Заменяет карту новой картой с введенными размерами |
| 4 | `Place Unit` | `PlaceUnitAction` | Переносит юнита из пула на карту по координатам |
| 5 | `Give Item to Unit` | `PlaceItemAction` | Переносит предмет из пула в инвентарь юнита |
| 6 | `Save Project to JSON` | `SaveProjectAction` | Сохраняет проект в `saves/<name>.json` |
| 7 | `Load Project from JSON` | `LoadProjectAction` | Загружает проект из `saves/` |
| 8 | `Run Simulation` | `RunSimulationAction` | Открывает runtime с картой и HUD |
| 9 | `Exit App` | `ExitAppAction` | Инициирует завершение приложения |

Дополнительно: UUID для карты, юнитов и предметов; опциональная позиция юнита; инвентарь без жесткого лимита; цветовая индикация типов; логирование `INFO`/`WARN`/`ERROR`; стартовый проект `project_moon` с картой `Deafult Map` `10×10`.

## 3. Технологии

| Компонент | Технология |
|---|---|
| Язык | C++20 |
| UI/TUI | FTXUI 7.0.1 |
| JSON | nlohmann/json 3.11.3 |
| UUID | stduuid 1.2.3 |
| Сборка | CMake 3.20+, Ninja/Make, `FetchContent` |
| Хранение | `saves/*.json`, локальная файловая система |
| Логи | `logs/app.log` |
| Платформы | Linux, macOS, Windows (проверена Linux-сборка) |

## 4. Архитектура
**Слои и ответственность:**

| Слой | Ключевые модули | Ответственность |
|---|---|---|
| Core | `core/models/`, `core/runtime/`, `core/interfaces/` | Доменные модели, `GameEngine`, порты; без FTXUI/JSON/FS |
| Adapters | `state-manager`, `editor/`, `runtime_ui/` | Состояния приложения, меню, девять команд, презентер |
| Infrastructure | `json_project_repository`, `logger_*` | JSON-хранилище, файловые логи, FTXUI-модалки |
| Composition Root | `TacticalGameEngine.cpp` | Сборка реализаций и главный цикл |

**Структура:** `TacticalGameEngine/` — корень solution; `TacticalGameEngine/src/` — `core`, `adapters`, `infrastcructure`; `docs/` — требования и жизненный цикл; `saves/` и `logs/` создаются при запуске.

**Паттерны:** Command (`IEditorAction` + 9 действий), State (`StateManager`), Presenter (`IGamePresenter`), Repository (`IProjectRepository`), Ports & Adapters (`ILogger`, `IProjectRepository`, `IGamePresenter`), RAII/Composition Root.

**Поток выполнения:** `main()` создает `saves/`, логгер, проект, репозиторий и `StateManager`; цикл `while (!isExiting())` вызывает `update()`. В `Editor` меню выполняет выбранное действие над `EditorState`. В `Runtime` `GameEngine::update()` блокирующе вызывает презентер: `Enter` продолжает просмотр, `q` возвращает проект в редактор.

## 5. Сборка и запуск

**Требования:** CMake 3.20+, C++20 (GCC 11+, Clang 14+, MSVC 2022+), Ninja или Make, Git и сеть при первой конфигурации, терминал не меньше `80×24`.

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
./build/TacticalGameEngine/TacticalGameEngine
```

**Windows (Visual Studio):**

```powershell
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
```

**Офлайн-сборка** (после первой загрузки зависимостей):

```bash
cmake -S . -B build -DFETCHCONTENT_FULLY_DISCONNECTED=ON
cmake --build build -j
```

При необходимости путь к зависимостям задается через `FETCHCONTENT_SOURCE_DIR_STDUUID`, `FETCHCONTENT_SOURCE_DIR_NLOHMANN_JSON`, `FETCHCONTENT_SOURCE_DIR_FTXUI`.

**Тесты и покрытие** (нужен GoogleTest; для покрытия — `gcovr`):

```bash
cmake -S . -B build -DTGE_BUILD_TESTS=ON && cmake --build build -j
ctest --test-dir build --output-on-failure
cmake -S . -B build-coverage -DTGE_ENABLE_COVERAGE=ON -DTGE_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug
cmake --build build-coverage --target coverage
```

Подробности — [`docs/test_plan.md`](docs/test_plan.md), [`docs/test_cases.md`](docs/test_cases.md) и [`docs/execution_results.md`](docs/execution_results.md).

**Первый запуск:** в текущем рабочем каталоге создаются `saves/` и `logs/`, открывается меню, загружается проект `project_moon` с картой `10×10`, типами `ENEMY`/`FRIEND` и `WEAPON`/`POTION`. Далее: создать юнита и предмет → при необходимости изменить карту → разместить юнита → сохранить/загрузить → `Run Simulation`.

## 6. Документация и лабораторные

- [Требования](docs/requirements.md), [жизненный цикл юнита](docs/unit-lifecycle.md), [верификация](docs/verification.md).
- [Демонстрационный гид ЛР3](docs/demo_guide.md): план тестирования, 38 тест-кейсов, результаты и доказательства.
- [Демонстрационный гид ЛР5](lab5/demo_guide.md): нагрузочное тестирование, точка деградации, bottleneck, статический анализ и трассируемость.
- [Отчёт ЛР5](lab5/REPORT.md), [план нагрузки](lab5/docs/load_test_plan.md), [матрица трассируемости](lab5/traceability/traceability.md).