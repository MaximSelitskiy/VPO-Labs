# TC-RT-04 — PASS

- **Приоритет:** P1
- **Метод:** M/A
- **Требование:** FR-RT-04
- **Модуль/подмодуль:** Runtime / выход
- **Заглавие:** Выход из runtime по q
- **Исходные данные:** Runtime; проект с юнитом
- **Шаги:**
  1. Нажать q.
  2. Проверить Editor, проект и лог.
- **Ожидаемый результат:** Runtime→Editor; проект сохранён; GameEngine освобождён; INFO; без зависания.
- **Фактический результат:** В логе ENGINE WAS STOPPED, GAME SESSION FINISHED, EDITOR IS RUNNING; открыт Editor; юнит и позиция сохранены; сценарий проходит.
- **Дефект:** —
- **Файлы:** 01-runtime.png, 01-runtime.txt, 02-runtime-enter.png, 02-runtime-enter.txt, 03-back-editor.png, 03-back-editor.txt, app.log

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.