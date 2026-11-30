# TC-RT-01 — PASS

- **Приоритет:** P0
- **Метод:** M/A
- **Требование:** FR-RT-01, FR-RT-02
- **Модуль/подмодуль:** Runtime / вход и HUD
- **Заглавие:** Вход в runtime, карта, HUD и пустой мир
- **Исходные данные:** Проект с юнитами и проект без юнитов
- **Шаги:**
  1. Run Simulation.
  2. Проверить карту и HUD.
  3. Выйти по q и повторить для пустого проекта.
- **Ожидаемый результат:** Editor→Runtime; GameEngine создан и запущен один раз; карта W×H; HUD; при отсутствии юнитов — сообщение.
- **Фактический результат:** В логе PREPARING, ENGINE STARTED, ENGINE IS RUNNNING; карта 10×10 и HUD отрисованы; для пустого мира — NO UNITS PLACED ON MAP; AppLifecycleScenario проходит.
- **Дефект:** —
- **Файлы:** 01-runtime.png, 01-runtime.txt, 02-runtime-empty.png, 02-runtime-empty.txt, app.log, app.log.empty

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.