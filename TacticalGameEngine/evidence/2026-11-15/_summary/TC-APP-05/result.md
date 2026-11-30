# TC-APP-05 — PASS

- **Приоритет:** P1
- **Метод:** M/I
- **Требование:** FR-ED-06
- **Модуль/подмодуль:** Диалоги / отмена
- **Заглавие:** Отмена диалогов не меняет проект
- **Исходные данные:** Editor; диалоги Create Unit, Place, Resize, Save, Load
- **Шаги:**
  1. Открыть каждый диалог.
  2. Закрыть без подтверждения (q или Esc).
  3. Проверить лог и состояние проекта.
- **Ожидаемый результат:** Ни один диалог не меняет модель; в лог пишется INFO об отмене.
- **Фактический результат:** Save: SAVE CANCELLED; Resize: MAP RESIZE CANCELLED; Place: ACTION CANCELLED; Create Unit: UNIT CREATION CANCELLED; изменений в проекте нет.
- **Дефект:** —
- **Файлы:** 01-save-dialog.png, 01-save-dialog.txt, 02-after-save-cancel.png, 02-after-save-cancel.txt, 03-resize-dialog.png, 03-resize-dialog.txt, 04-after-resize-cancel.png, 04-after-resize-cancel.txt, 05-create-cancel.png, 05-create-cancel.txt, app.log

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.