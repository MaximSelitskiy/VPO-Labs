# TC-SER-06 — PASS

- **Приоритет:** P1
- **Метод:** M/I
- **Требование:** FR-SER-06
- **Модуль/подмодуль:** Загрузка / ошибки
- **Заглавие:** Загрузка при отсутствии и повреждении файлов
- **Исходные данные:** Пустой saves/; saves/broken.json с обрезанным JSON
- **Шаги:**
  1. Load при пустом saves/.
  2. Load broken.json.
  3. Проверить сообщение, проект и процесс.
- **Ожидаемый результат:** При отсутствии файлов — сообщение; битый JSON — видимая ошибка; проект не изменён; приложение не падает.
- **Фактический результат:** Показан WARNING NO SAVE FILES FOUND; для broken.json — ERROR CRITICAL ERROR DURING LOADING (parse_error.101); после закрытия окна Editor работает, проект прежний.
- **Дефект:** —
- **Файлы:** 01-no-files.png, 01-no-files.txt, 02-load-list.png, 02-load-list.txt, 03-broken-error.png, 03-broken-error.txt, 04-after-dismiss.png, 04-after-dismiss.txt, app.log.no-files, app.log.broken

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.