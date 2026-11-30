# TC-SER-05 — FAIL

- **Приоритет:** P0
- **Метод:** M/I
- **Требование:** FR-SER-05, FR-SER-07
- **Модуль/подмодуль:** Сохранение / round-trip
- **Заглавие:** Round-trip: сохранение идентичности модели
- **Исходные данные:** Фикстура: map.id=map-fixed-id, кастомные каталоги, item_pool UUID, items_in_world; 100 предметов в инвентаре
- **Шаги:**
  1. Load load100.json.
  2. Save → saved_full.json.
  3. Сравнить map.id, каталоги, UUID предметов пула и мира, items_in_world, позиции, инвентарь.
- **Ожидаемый результат:** Восстановлены map.id, UUID всех предметов, каталоги, items_in_world, позиции и инвентарь; дубликатов UUID нет; есть schema_version.
- **Фактический результат:** UUID юнитов, позиция (2,3) и 100 inventory UUID сохранены; map.id заменён новым, каталоги сброшены до ENEMY/FRIEND и WEAPON/POTION, item_pool UUID заменён новым, items_in_world отсутствует, schema_version нет.
- **Дефект:** ISSUE-008
- **Файлы:** 01-loaded.png, 01-loaded.txt, 02-saved.png, 02-saved.txt, load100.json, saved_full.json, alpha.json, beta.json, app.log, app.log.save_load

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.