# TC-SER-07 — FAIL

- **Приоритет:** P1
- **Метод:** M/I
- **Требование:** FR-SER-03, FR-SER-05
- **Модуль/подмодуль:** Сохранение / пустой проект
- **Заглавие:** Сохранение и загрузка пустого проекта
- **Исходные данные:** Новый проект без юнитов и предметов
- **Шаги:**
  1. Save → empty.
  2. Открыть empty.json.
  3. Load empty.json.
  4. Проверить ключи и состояние.
- **Ожидаемый результат:** Ключи unit_pool, units_in_world, item_pool и items_in_world присутствуют и равны []; load проходит без исключения; модель эквивалентна.
- **Фактический результат:** В empty.json нет unit_pool, units_in_world, item_pool и items_in_world; load проходит только потому, что operator[] создаёт null, а range-for по null пуст; схема неполная.
- **Дефект:** ISSUE-008
- **Файлы:** 01-after-save.png, 01-after-save.txt, 02-load-list.png, 02-load-list.txt, 03-after-load.png, 03-after-load.txt, 04-after-dismiss.png, 04-after-dismiss.txt, empty.json, app.log

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.