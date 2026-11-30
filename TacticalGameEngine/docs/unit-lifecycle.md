# Жизненный цикл юнита

**Сущность:** `Engine::Core::Models::Unit`.
**Связанные требования:** FR-UNI-01…06, FR-INV-01…04, FR-SER-03…08, FR-ST-01/02.
**Контейнеры:** `unit_pool_` — созданные, но не размещённые юниты; `units_in_world_` — размещённые; `inventory_` — предметы юнита. Сохранение — снимок, а не отдельное состояние.

## 1. Состояния

| Состояние | Определение | Где хранится | Допустимо |
|---|---|---|---|
| Absent | Юнита ещё нет | — | начальное |
| InPool | Создан, не размещён, `position_ == nullopt` | `unit_pool_` | да |
| Placed | Размещён, `position_` задана и в границах | `units_in_world_` | да |
| Removed | Удалён из проекта | нигде | да (API/будущий UI) |
| PoolWithPosition | Аномалия: в пуле, но с позицией | `unit_pool_` | нет |
| ProjectClosed | Проект уничтожен/приложение завершено | — | терминальное |

Состояние **Saved** не вводится: один и тот же юнит может одновременно находиться в `InPool`/`Placed` и иметь сохранённую копию на диске.

## 2. Целевая модель (TO-BE) ![](images/image.png)

### 2.1. Переходы

| ID | Из | Событие | Условие | Действие | В |
|---|---|---|---|---|---|
| U-T01 | Absent | `Create Unit` + `Enter` | тип есть в каталоге; имя непустое после trim; длина ≤64 | создать UUID; `addUnitToPool` | InPool |
| U-T02 | InPool | `Give Item to Unit` | предмет есть в пуле; юнит выбран | извлечь предмет; `unit.addItem` | InPool |
| U-T03 | InPool | `Place Unit` + `Enter` | пул непуст; `1 ≤ x ≤ W`; `1 ≤ y ≤ H`; клетка свободна | `setPosition`; `spawnUnit`; удалить из пула | Placed |
| U-T04 | Placed | `Give Item to Unit` | предмет есть в пуле; размещённый юнит выбран | извлечь предмет; `unit.addItem` | Placed |
| U-T05 | InPool/Placed | `Remove Unit` | пользователь подтвердил | удалить из контейнера | Removed |
| U-T06 | InPool/Placed | `Exit App` / закрытие проекта | проект сохранён или подтверждена потеря | освободить `Project` | ProjectClosed / `[*]` |
| U-T07 | InPool/Placed | `Save Project` | файл доступен для записи | сериализовать снимок | без перехода |
| U-T08 | с диска | `Load Project` | JSON валиден; запись в `unit_pool` без `pos` | восстановить Unit; `addUnitToPool` | InPool |
| U-T09 | с диска | `Load Project` | JSON валиден; запись в `units_in_world`, `pos` в границах | восстановить Unit; `spawnUnit` | Placed |
| U-T10 | InPool/Placed | `SIGINT`, фатальная ошибка | — | аварийное завершение с восстановлением терминала | `[*]` |