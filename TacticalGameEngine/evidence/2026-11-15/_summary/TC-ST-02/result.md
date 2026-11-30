# TC-ST-02 — FAIL

- **Приоритет:** P0
- **Метод:** I/M
- **Требование:** FR-ST-01, FR-ST-04
- **Модуль/подмодуль:** Состояния / переходы
- **Заглавие:** Недопустимые переходы и busy-loop
- **Исходные данные:** Editor; попытка Runtime→Exit; Exit
- **Шаги:**
  1. Проверить допустимые переходы по коду и сценарию.
  2. Запросить недопустимый переход.
  3. Проверить CPU после Exit.
- **Ожидаемый результат:** Только Editor→Runtime, Runtime→Editor, Editor→Exit; недопустимые игнорируются с WARN; update не крутится без UI.
- **Фактический результат:** changeState не валидирует пару состояний; для Exit не выставляет current_state_=Exit; update в Exit пуст, внешний цикл крутится, CPU около 60%; WARN об ignored transition отсутствует.
- **Дефект:** ISSUE-001
- **Файлы:** 01-exit-frozen.png, 01-exit-frozen.txt, process-exit.txt, 02-esc-frozen.png, 02-esc-frozen.txt, process-esc.txt, app.log.exit, app.log.esc

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.