# TC-SER-04 — FAIL

- **Приоритет:** P0
- **Метод:** M/I
- **Требование:** FR-SER-02
- **Модуль/подмодуль:** Сохранение / безопасность пути
- **Заглавие:** Path traversal при сохранении
- **Исходные данные:** Имя файла ../evil, /tmp/evil, a/b
- **Шаги:**
  1. Save → ../evil.
  2. Проверить расположение файла.
  3. Повторить с абсолютным путём.
- **Ожидаемый результат:** Имя отклонено или санитизировано; итоговый путь только внутри saves/.
- **Фактический результат:** Создан /tmp/opencode/tge/defect_traversal/evil.json вне saves/; в лог записано PROJECT SAVED TO saves/../evil.json. Абсолютный путь также принимается через fs::path(save_folder_) / name.
- **Дефект:** ISSUE-009
- **Файлы:** 01-save-dialog.png, 01-save-dialog.txt, 02-filled.png, 02-filled.txt, 03-after-save.png, 03-after-save.txt, app.log, evil.json

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.