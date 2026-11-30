# Соответствие тестов требованиям

**Проект:** Tactical Game Engine. **Дата:** 2026-11-02.
**Набор:** 16 GoogleTest-кейсов: 8 обычных и 8 параметризованных (2 набора по 4 значения). Запуск — через `ctest` или `build/tests/tge_tests`.

## 1. Сводка

| № | Требование | Статус | Где смотреть |
|---:|---|---|---|
| 1 | Параметризованные тесты для разных наборов данных | ✅ Да | `Bounds/MapBoundsParameterizedTest.ChecksCoordinatesAgainstMapBounds/*`, `Placement/PlacementParameterizedTest.PlacesOnlyValidCoordinates/*` |
| 2 | Негативные тесты: исключения, некорректный ввод, граничные случаи | ✅ Да | `ProjectPlacementTest.*`, `JsonProjectRepositoryTest.MissingFilesAreRejectedWithoutThrowingOrCreatingArtifacts`, `MapTest.ValidatesOneBasedCoordinatesAndRejectsOutOfBounds` |
| 3 | Независимость тестов и отсутствие зависимости от порядка запуска | ✅ Да | Все тесты; изоляция через локальные объекты и `TempDir` |
| 4 | Моки для замены зависимостей в юнит-тестах | ✅ Да, ручные test doubles | `PresenterStub` и `FakeLogger`; `GameEngineTest.StartsAndStopsFollowingPresenterDecision` |

## 2. Параметризованные тесты

Добавлены два параметризованных теста в `tests/unit/core_domain_tests.cpp`.

### 2.1. Границы карты

```cpp
TEST_P(MapBoundsParameterizedTest, ChecksCoordinatesAgainstMapBounds)
```

Карта 10×8, четыре набора данных:

| x | y | Ожидаемый результат |
|---:|---:|---|
| 1 | 1 | `true` |
| 10 | 8 | `true` |
| 0 | 1 | `false` |
| 11 | 8 | `false` |

Проверяется одна и та же функция `Map::isInBounds` на валидных и невалидных координатах.

### 2.2. Размещение юнита

```cpp
TEST_P(PlacementParameterizedTest, PlacesOnlyValidCoordinates)
```

Карта проекта по умолчанию 10×10, четыре набора данных:

| x | y | Ожидаемый результат |
|---:|---:|---|
| 1 | 1 | `true` |
| 10 | 10 | `true` |
| 0 | 1 | `false` |
| 11 | 10 | `false` |

Для каждого набора создаётся новый `Project` и новый юнит. Дополнительно проверяется, что при успехе юнит уходит в `units_in_world`, а при ошибке остаётся в `unit_pool`.

Запуск только параметризованных тестов:

```bash
./build/tests/tge_tests --gtest_filter='*ParameterizedTest*'
```

## 3. Негативные тесты

| Тест | Файл:строка | Что проверяется |
|---|---|---|
| `MapTest.ValidatesOneBasedCoordinatesAndRejectsOutOfBounds` | `tests/unit/core_domain_tests.cpp:53` | Нулевые координаты и выход за границы `W/H` отклоняются |
| `ProjectPlacementTest.RejectsUnknownUnitAndOutOfBoundsCoordinates` | `tests/unit/core_domain_tests.cpp:109` | Неизвестный ID и координаты вне карты; юнит не перемещается |
| `ProjectPlacementTest.MovesUnitToWorldAndRejectsOccupiedCell` | `tests/unit/core_domain_tests.cpp:128` | Занятая клетка отклоняется, второй юнит размещается на свободной |
| `JsonProjectRepositoryTest.MissingFilesAreRejectedWithoutThrowingOrCreatingArtifacts` | `tests/integration/json_repository_tests.cpp:72` | Отсутствующий файл и отсутствующий каталог сохранения; ошибки логируются, исключения не вылетают, файл-артефакт не создаётся |

**Про исключения:** контракт `JsonProjectRepository` в этих сценариях — не бросать исключения. Поэтому тест использует `EXPECT_NO_THROW`, проверяет `nullptr` после загрузки и непустой `FakeLogger::errors`, а не `EXPECT_THROW`. Если по заданию требуется именно тест с ожидаемым исключением, такого теста в текущем наборе нет.

## 4. Независимость тестов

Каждый тест создаёт собственные объекты:

- `Project`, `Map`, `Unit`, `StateManager`, `JsonProjectRepository` создаются внутри теста;
- `FakeLogger` создаётся локально через `std::make_shared`;
- файлы для интеграционных тестов создаются в `TempDir` (`tests/support/test_support.h:25`) — уникальный каталог на каждый экземпляр, удаляется в деструкторе;
- параметризованные кейсы не делят состояние: каждый экземпляр создаёт свой `Map`/`Project`;
- нет общего изменяемого `static`-состояния и общего файла между тестами;
- тесты не полагаются на порядок выполнения: каждый кейс самодостаточен.

Проверка изоляции:

```bash
# Параметризованные тесты отдельно
./build/tests/tge_tests --gtest_filter='*ParameterizedTest*'

# Каждый тест отдельно
./build/tests/tge_tests --gtest_filter='MapTest.*'
./build/tests/tge_tests --gtest_filter='ProjectPlacementTest.*'
./build/tests/tge_tests --gtest_filter='JsonProjectRepositoryTest.*'
./build/tests/tge_tests --gtest_filter='ProjectScenario.*'

# Случайный порядок и повторные прогоны
./build/tests/tge_tests --gtest_shuffle --gtest_repeat=5
```

`ctest` запускает один CTest-тест `tge_tests`, внутри которого GoogleTest выполняет 16 кейсов; независимость обеспечивается на уровне каждого кейса, а не отдельного процесса CTest.

## 5. Моки и подмена зависимостей

В юнит-тестах используются ручные тест-двойники:

| Двойник | Файл:строка | Заменяет | Как используется |
|---|---|---|---|
| `PresenterStub` | `tests/unit/core_domain_tests.cpp:17` | `IGamePresenter` | Управляет `keep_running`, считает вызовы `present()`; позволяет проверить запуск/остановку `GameEngine` без реального TUI |
| `FakeLogger` | `tests/support/test_support.h:12` | `ILogger` | Собирает `info/warn/errors`; используется в unit-, integration- и scenario-тестах |

Ключевой пример — `GameEngineTest.StartsAndStopsFollowingPresenterDecision` (`tests/unit/core_domain_tests.cpp:154`):

- `GameEngine` получает `PresenterStub` вместо `GameTerminalPresenter`;
- после `start()` проверяется, что `present()` вызван;
- после `keep_running = false` движок останавливается;
- реальный терминал, ввод-вывод и TUI в тесте не участвуют.

`FakeLogger` также подменяет реальный логгер в тестах размещения юнитов, JSON-репозитория и сценариев.

**Уточнение:** это hand-written doubles (stub/fake), а не Google Mock. Если требование подразумевает именно `MOCK_METHOD`/`EXPECT_CALL`, текущий набор формально его не закрывает, хотя замена зависимостей через интерфейсы выполнена.

## 6. Итог

- Параметризованные тесты добавлены: 2 набора по 4 значения.
- Негативные тесты и изоляция тестов закрыты.
- Подмена зависимостей закрыта через `PresenterStub`/`FakeLogger`; при строгой трактовке «мок = Google Mock» требуется доработка.
