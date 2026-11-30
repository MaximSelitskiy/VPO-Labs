# TC-SER-02 — FAIL

- **Приоритет:** P1
- **Метод:** M/I
- **Требование:** FR-SER-01
- **Модуль/подмодуль:** Сохранение / диалог
- **Заглавие:** Режимы сохранения, расширение и пустое имя
- **Исходные данные:** Существующий alpha.json; новый файл beta; имя с .json; пустое имя
- **Шаги:**
  1. Save → Overwrite alpha.
  2. Tab → Create New File → beta.
  3. Повторить с beta.json.
  4. Оставить имя пустым и нажать Enter.
- **Ожидаемый результат:** Перезапись и создание работают; имя без .json получает расширение; пустое имя отклоняется с видимой ошибкой.
- **Фактический результат:** Перезапись и создание работают, .json добавляется; пустое имя не создаёт файл, но и не показывает ошибку — Enter просто игнорируется, диалог остаётся.
- **Дефект:** ISSUE-014
- **Файлы:** 01-overwrite-dialog.png, 01-overwrite-dialog.txt, 02-create-new-tab.png, 02-create-new-tab.txt, 03-beta-filled.png, 03-beta-filled.txt, 04-empty-name.png, 04-empty-name.txt, 05-empty-result.png, 05-empty-result.txt, 06-overwrite-select.png, 06-overwrite-select.txt, app.log, app.log.filename

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.