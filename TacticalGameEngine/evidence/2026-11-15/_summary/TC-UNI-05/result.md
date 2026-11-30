# TC-UNI-05 — PASS

- **Приоритет:** P1
- **Метод:** M/A
- **Требование:** FR-UNI-05
- **Модуль/подмодуль:** Юниты / занятая клетка
- **Заглавие:** Размещение в занятую клетку
- **Исходные данные:** Scout в мире в (2,3); Raider в пуле
- **Шаги:**
  1. Place Unit.
  2. Выбрать Raider.
  3. Ввести (2,3).
  4. Enter.
  5. Проверить лог и пул.
- **Ожидаемый результат:** Размещение отклонено с видимым сообщением; Raider остаётся в пуле; Scout не изменён.
- **Фактический результат:** Показан ERROR modal FAILED TO PLACE UNIT: CELL IS OCCUPIED OR OUT OF BOUNDS; Raider остаётся в пуле, Scout — в мире; MovesUnitToWorldAndRejectsOccupiedCell проходит.
- **Дефект:** —
- **Файлы:** 01-occupied-dialog.png, 01-occupied-dialog.txt, 02-occupied-filled.png, 02-occupied-filled.txt, 03-occupied-error.png, 03-occupied-error.txt, app.log

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.