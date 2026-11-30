# Доказательства выполнения тестов (2026-11-15)

Каталог содержит по одному подкаталогу на тест-кейс. В каждом: `result.md`, PNG-рендеры терминала 80×24, текстовые снимки экранов, копии `logs/app.log` и JSON-артефакты. Сводные результаты автотестов — в `_summary/`.

PNG получены из реального PTY-сеанса приложения и отрендерены скриптом `tools/terminal_capture.py`; это не системные скриншоты окна терминала. Для живого снимка запустите приложение в терминале 80×24 и повторите шаги из `result.md`.

| ID | Pri | Статус | Заглавие | Файлы |
|---|:---:|:---:|---|---|
| TC-APP-01 | P0 | **PASS** | Запуск, девять пунктов меню и стартовая карта | 01-main-menu.png, 01-main-menu.txt, 02-menu-down.png, 02-menu-down.txt, 03-menu-down-exit.png, 03-menu-down-exit.txt, 04-map-10x10.png, 04-map-10x10.txt, app.log |
| TC-APP-02 | P1 | **FAIL** | Esc в главном меню отменяет меню | 01-before-esc.png, 01-before-esc.txt, 02-after-esc.png, 02-after-esc.txt, app.log, process.txt, app.log.esc_probe |
| TC-APP-03 | P1 | **FAIL** | Ввод q/Q в текстовые поля | 01-typed-name.png, 01-typed-name.txt, 02-after-q.png, 02-after-q.txt, 03-create-dialog.png, 03-create-dialog.txt, 04-typed-q.png, 04-typed-q.txt, 05-after-q.png, 05-after-q.txt, app.log |
| TC-APP-04 | P1 | **FAIL** | Пустые, пробельные и слишком длинные имена | 01-empty-enter.png, 01-empty-enter.txt, 02-spaces-filled.png, 02-spaces-filled.txt, 03-spaces-created.png, 03-spaces-created.txt, 04-place-spaces.png, 04-place-spaces.txt, 05-70chars-filled.png, 05-70chars-filled.txt, 06-70chars-created.png, 06-70chars-created.txt, 07-place-70chars.png, 07-place-70chars.txt, app.log |
| TC-APP-05 | P1 | **PASS** | Отмена диалогов не меняет проект | 01-save-dialog.png, 01-save-dialog.txt, 02-after-save-cancel.png, 02-after-save-cancel.txt, 03-resize-dialog.png, 03-resize-dialog.txt, 04-after-resize-cancel.png, 04-after-resize-cancel.txt, 05-create-cancel.png, 05-create-cancel.txt, app.log |
| TC-APP-06 | P2 | **FAIL** | Добавление пользовательского типа через UI | 01-main-menu.png, 01-main-menu.txt, 02-unit-types.png, 02-unit-types.txt, 03-item-types.png, 03-item-types.txt, app.log |
| TC-UNI-01 | P0 | **PASS** | Создание юнита | 01-create-unit-filled.png, 01-create-unit-filled.txt, app.log, alpha.json |
| TC-UNI-02 | P1 | **PASS** | Создание предмета | 01-item-dialog.png, 01-item-dialog.txt, 02-item-filled.png, 02-item-filled.txt, app.log |
| TC-UNI-03 | P0 | **PASS** | Размещение юнита внутри карты | 01-place-dialog.png, 01-place-dialog.txt, 02-place-filled.png, 02-place-filled.txt, 03-after-place.png, 03-after-place.txt, app.log |
| TC-UNI-04 | P0 | **FAIL** | Неверные координаты и строгий разбор | 01-zero-filled.png, 01-zero-filled.txt, 02-zero-error.png, 02-zero-error.txt, 03-oob-filled.png, 03-oob-filled.txt, 04-oob-error.png, 04-oob-error.txt, 05-2abc-filled.png, 05-2abc-filled.txt, 06-after-2abc-submit.png, 06-after-2abc-submit.txt, app.log, app.log.strict |
| TC-UNI-05 | P1 | **PASS** | Размещение в занятую клетку | 01-occupied-dialog.png, 01-occupied-dialog.txt, 02-occupied-filled.png, 02-occupied-filled.txt, 03-occupied-error.png, 03-occupied-error.txt, app.log |
| TC-UNI-06 | P1 | **PASS** | Place Unit при пустом пуле | 01-place-empty.png, 01-place-empty.txt, app.log |
| TC-UNI-07 | P1 | **FAIL** | Соответствие 1-based координат и рендера | 01-runtime.png, 01-runtime.txt, 02-runtime-enter.png, 02-runtime-enter.txt, app.log |
| TC-UNI-08 | P1 | **PASS** | UUID и нахождение ровно в одном контейнере | 01-gtest.png, 01-gtest.txt, alpha.json, ctest.log, gtest.xml |
| TC-MAP-01 | P1 | **PASS** | Корректный resize карты | 01-width20.png, 01-width20.txt, 02-height15.png, 02-height15.txt, 03-after-resize.png, 03-after-resize.txt, 04-reopen.png, 04-reopen.txt, app.log |
| TC-MAP-02 | P0 | **FAIL** | Неверные размеры и переполнение short | 01-zero-submit.png, 01-zero-submit.txt, 02-zero-reopen.png, 02-zero-reopen.txt, 03-201-submit.png, 03-201-submit.txt, 04-201-reopen.png, 04-201-reopen.txt, 05-2abc-submit.png, 05-2abc-submit.txt, 06-2abc-reopen.png, 06-2abc-reopen.txt, 07-40000-submit.png, 07-40000-submit.txt, 08-40000-reopen.png, 08-40000-reopen.txt, app.log.201, app.log.2abc, app.log.40000 |
| TC-MAP-03 | P0 | **FAIL** | Resize при юните за новыми границами | 01-placed-10-10.png, 01-placed-10-10.txt, 02-resize-5x5.png, 02-resize-5x5.txt, 03-map-5x5.png, 03-map-5x5.txt, 04-runtime-5x5.png, 04-runtime-5x5.txt, app.log |
| TC-INV-01 | P1 | **PASS** | Выдача предмета юниту в пуле | 01-give-item-dialog.png, 01-give-item-dialog.txt, app.log, alpha.json |
| TC-INV-02 | P1 | **FAIL** | Выдача предмета размещённому юниту | 01-unit-pool-empty.png, 01-unit-pool-empty.txt, app.log |
| TC-INV-03 | P1 | **PASS** | Пустые наборы при выдаче предмета | 01-item-pool-empty.png, 01-item-pool-empty.txt, app.log, app.log.unit-pool-empty |
| TC-INV-04 | P2 | **PASS** | Инвентарь из 100 предметов и round-trip | 01-loaded.png, 01-loaded.txt, 02-saved.png, 02-saved.txt, load100.json, saved_full.json, app.log |
| TC-SER-01 | P0 | **PASS** | Сохранение полной модели | 01-save-filled.png, 01-save-filled.txt, alpha.json, app.log |
| TC-SER-02 | P1 | **FAIL** | Режимы сохранения, расширение и пустое имя | 01-overwrite-dialog.png, 01-overwrite-dialog.txt, 02-create-new-tab.png, 02-create-new-tab.txt, 03-beta-filled.png, 03-beta-filled.txt, 04-empty-name.png, 04-empty-name.txt, 05-empty-result.png, 05-empty-result.txt, 06-overwrite-select.png, 06-overwrite-select.txt, app.log, app.log.filename |
| TC-SER-03 | P0 | **FAIL** | Ошибка записи файла | 01-error-modal.png, 01-error-modal.txt, 02-after-dismiss.png, 02-after-dismiss.txt, app.log |
| TC-SER-04 | P0 | **FAIL** | Path traversal при сохранении | 01-save-dialog.png, 01-save-dialog.txt, 02-filled.png, 02-filled.txt, 03-after-save.png, 03-after-save.txt, app.log, evil.json |
| TC-SER-05 | P0 | **FAIL** | Round-trip: сохранение идентичности модели | 01-loaded.png, 01-loaded.txt, 02-saved.png, 02-saved.txt, load100.json, saved_full.json, alpha.json, beta.json, app.log, app.log.save_load |
| TC-SER-06 | P1 | **PASS** | Загрузка при отсутствии и повреждении файлов | 01-no-files.png, 01-no-files.txt, 02-load-list.png, 02-load-list.txt, 03-broken-error.png, 03-broken-error.txt, 04-after-dismiss.png, 04-after-dismiss.txt, app.log.no-files, app.log.broken |
| TC-SER-07 | P1 | **FAIL** | Сохранение и загрузка пустого проекта | 01-after-save.png, 01-after-save.txt, 02-load-list.png, 02-load-list.txt, 03-after-load.png, 03-after-load.txt, 04-after-dismiss.png, 04-after-dismiss.txt, empty.json, app.log |
| TC-SER-08 | P1 | **PASS** | Замена EditorState после загрузки | 01-load-dialog.png, 01-load-dialog.txt, 02-after-load.png, 02-after-load.txt, app.log, ctest.log |
| TC-RT-01 | P0 | **PASS** | Вход в runtime, карта, HUD и пустой мир | 01-runtime.png, 01-runtime.txt, 02-runtime-empty.png, 02-runtime-empty.txt, app.log, app.log.empty |
| TC-RT-02 | P0 | **FAIL** | Видимость юнитов в runtime | 01-runtime.png, 01-runtime.txt, 02-runtime-enter.png, 02-runtime-enter.txt, 03-runtime-5x5.png, 03-runtime-5x5.txt, app.log |
| TC-RT-03 | P1 | **FAIL** | Шаг симуляции по Enter | 01-runtime-before.png, 01-runtime-before.txt, 02-runtime-after-enter.png, 02-runtime-after-enter.txt, app.log |
| TC-RT-04 | P1 | **PASS** | Выход из runtime по q | 01-runtime.png, 01-runtime.txt, 02-runtime-enter.png, 02-runtime-enter.txt, 03-back-editor.png, 03-back-editor.txt, app.log |
| TC-RT-05 | P1 | **PASS** | Завершение презентера и возврат в Editor | 01-gtest.png, 01-gtest.txt, ctest.log, gtest.xml |
| TC-ST-01 | P0 | **FAIL** | Выход из приложения через Exit App | 01-before-exit.png, 01-before-exit.txt, 02-after-exit.png, 02-after-exit.txt, process.txt, app.log |
| TC-ST-02 | P0 | **FAIL** | Недопустимые переходы и busy-loop | 01-exit-frozen.png, 01-exit-frozen.txt, process-exit.txt, 02-esc-frozen.png, 02-esc-frozen.txt, process-esc.txt, app.log.exit, app.log.esc |
| TC-LOG-01 | P1 | **PASS** | Формат журнала и модальные WARN/ERROR | 01-error-modal.png, 01-error-modal.txt, 02-warning-modal.png, 02-warning-modal.txt, app.log, app.log.warning, app.log.error |
| TC-LOG-02 | P2 | **FAIL** | Логирование из активного TUI без вложенного Fullscreen | logger_ftxui.h, 01-error-modal.png, 01-error-modal.txt, app.log |

## Сводные файлы

- `_summary/ctest.log` — `ctest --output-on-failure`;
- `_summary/gtest.xml` — JUnit-подобный XML GoogleTest;
- `_summary/gtest-stdout.log` — полный вывод 16 тестов.

## Воспроизведение

```bash
cd /path/to/TacticalGameEngine
cmake -S . -B build -G Ninja -DTGE_BUILD_TESTS=ON
cmake --build build -j
ctest --test-dir build --output-on-failure

cd /path/to/clean/workdir
/path/to/build/TacticalGameEngine/TacticalGameEngine
```

Для автоматического снятия экранов:

```bash
python3 evidence/2026-11-15/tools/terminal_capture.py  # библиотека для запуска PTY
```

## Как снять «живой» скриншот

PNG в этом каталоге — рендеры реального PTY-вывода, а не снимки окна терминала. Чтобы получить системный скриншот:

1. Откройте терминал ровно `80×24` (например, `xterm -geometry 80x24` или окно терминала с таким размером).
2. Запустите приложение из чистого каталога:
   ```bash
   mkdir -p /tmp/tge-manual && cd /tmp/tge-manual
   /path/to/TacticalGameEngine/build/TacticalGameEngine/TacticalGameEngine
   ```
3. Повторите шаги из `evidence/2026-11-15/<TC-ID>/result.md`.
4. Сделайте снимок окна терминала (Print Screen / `gnome-screenshot` / `flameshot`) или запись экрана.
5. Для дефекта `ISSUE-001` дополнительно снимите `ps -o pid,stat,pcpu,etime,cmd -p <PID>` — процесс остаётся живым после `Exit App`.
6. Для path traversal (`ISSUE-009`) снимите `find . -maxdepth 2 -name 'evil.json' -ls` — файл появляется вне `saves/`.
7. Для runtime (`ISSUE-002`) разместите юнитов в `(2,3)` и `(10,10)` и снимите экран `Run Simulation`: HUD покажет обе координаты, на сетке будут видны не все юниты.

Снимки можно сохранить рядом с соответствующим `result.md`; имена произвольные, например `manual-exit.png`.