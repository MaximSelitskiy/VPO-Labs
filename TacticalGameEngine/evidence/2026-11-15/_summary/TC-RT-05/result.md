# TC-RT-05 — PASS

- **Приоритет:** P1
- **Метод:** A/I
- **Требование:** FR-RT-05
- **Модуль/подмодуль:** Runtime / завершение презентера
- **Заглавие:** Завершение презентера и возврат в Editor
- **Исходные данные:** PresenterStub возвращает false после первого кадра
- **Шаги:**
  1. GameEngine::update с presenter=false.
  2. Следующий StateManager::update.
  3. Проверить состояние.
- **Ожидаемый результат:** Движок останавливается, StateManager возвращает Editor, зависания нет.
- **Фактический результат:** GameEngineTest.StartsAndStopsFollowingPresenterDecision и AppLifecycleScenario подтверждают остановку и возврат; StateManager::update обрабатывает !isActive().
- **Дефект:** —
- **Файлы:** 01-gtest.png, 01-gtest.txt, ctest.log, gtest.xml

PNG — рендер реального PTY-вывода 80×24; текстовый снимок `.txt` содержит тот же экран.