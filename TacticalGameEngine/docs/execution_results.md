# Результаты выполнения тестов

| Параметр | Значение |
|---|---|
| Дата прогона | 2026-11-15 |
| Ревизия | `3bebe06` (`Lab 3 done`) + рабочая копия |
| Окружение | Linux x86_64, GCC 15.3.0, CMake 4.3.4, Ninja 1.13.2, терминал 80×24 |
| Автотесты | `ctest` — 16/16 PASS; `tge_tests` — 16 tests passed |
| Покрытие | 80,5% строк, 91,5% функций (gcovr, `build-coverage/coverage/index.html`) |
| Тест-кейсы | 38 запланировано, 38 выполнено |
| Методы | `A` — автоматизировано; `M` — ручной TUI-прогон; `I` — инспекция кода/логов/JSON |

**Итог:** PASS — 19/38 (50,0%), FAIL — 19/38 (50,0%). P0: 5/14 PASS; P1: 13/21 PASS; P2: 1/3 PASS. Критерий завершения тест-плана не достигнут; открыто 15 дефектов, из них 9 Critical/High; релиз блокирован дефектами ISSUE-001…009.

## 1. Статусы тест-кейсов

| ID | Pri | Статус | Метод | Фактический результат | Дефект | Доказательство |
|---|:---:|:---:|:---:|---|---|---|
| TC-APP-01 | P0 | **PASS** | M/I | Меню содержит 9 пунктов в требуемом порядке; ↓ перемещает подсветку; Resize открывает диалог с Current Map: Deafult Map [10x10]; saves/ и logs/app.log созданы. | — | `evidence/2026-11-15/TC-APP-01/` |
| TC-APP-02 | P1 | **FAIL** | M | Esc выбирает последний пункт Exit App: в логе EXITING APP и PROJECT SAFELY DEALLOCATED, процесс жив, CPU около 61%, экран заморожен. | ISSUE-006 (следствие — ISSUE-001) | `evidence/2026-11-15/TC-APP-02/` |
| TC-APP-03 | P1 | **FAIL** | M | При вводе q диалог закрывается с UNIT CREATION CANCELLED; символ в поле не появляется; введённое имя теряется. | ISSUE-005 | `evidence/2026-11-15/TC-APP-03/` |
| TC-APP-04 | P1 | **FAIL** | M | Пустой Enter игнорируется без сообщения; имена из трёх пробелов и из 70 символов создаются и попадают в пул (в логе UNIT ... SUCCESSFULLY CREATED). | ISSUE-010 | `evidence/2026-11-15/TC-APP-04/` |
| TC-APP-05 | P1 | **PASS** | M/I | Save: SAVE CANCELLED; Resize: MAP RESIZE CANCELLED; Place: ACTION CANCELLED; Create Unit: UNIT CREATION CANCELLED; изменений в проекте нет. | — | `evidence/2026-11-15/TC-APP-05/` |
| TC-APP-06 | P2 | **FAIL** | I/M | В меню девять действий, отдельного действия добавления типа нет; списки типов фиксированы; загрузка возвращает только ENEMY/FRIEND и WEAPON/POTION. | ISSUE-013 | `evidence/2026-11-15/TC-APP-06/` |
| TC-UNI-01 | P0 | **PASS** | M/A | Создан один юнит Scout/FRIEND; в JSON есть UUID; позиция отсутствует; units_in_world не изменился; сценарий CreatePlaceSaveLoad проходит. | — | `evidence/2026-11-15/TC-UNI-01/` |
| TC-UNI-02 | P1 | **PASS** | M/A | Создан один предмет Sword/WEAPON; UUID присутствует; инвентарь Scout не изменился до отдельной выдачи. | — | `evidence/2026-11-15/TC-UNI-02/` |
| TC-UNI-03 | P0 | **PASS** | M/A | В логе UNIT SUCCESSFULLY PLACED AT X:2 Y:3; в JSON юнит находится в units_in_world и отсутствует в пуле; ProjectPlacementTest проходит. | — | `evidence/2026-11-15/TC-UNI-03/` |
| TC-UNI-04 | P0 | **FAIL** | M/I | 0 и 11 корректно отклоняются с ERROR: Coordinates out of bounds; 2abc принимается как 2, юнит размещается в (2,3), так как std::stoi читает числовой префикс. | ISSUE-003 | `evidence/2026-11-15/TC-UNI-04/` |
| TC-UNI-05 | P1 | **PASS** | M/A | Показан ERROR modal FAILED TO PLACE UNIT: CELL IS OCCUPIED OR OUT OF BOUNDS; Raider остаётся в пуле, Scout — в мире; MovesUnitToWorldAndRejectsOccupiedCell проходит. | — | `evidence/2026-11-15/TC-UNI-05/` |
| TC-UNI-06 | P1 | **PASS** | M/I | Показан WARNING UNIT POOL IS EMPTY; в лог записан WARN; изменений в проекте нет. | — | `evidence/2026-11-15/TC-UNI-06/` |
| TC-UNI-07 | P1 | **FAIL** | M/I | HUD показывает (2,3) и (10,10), но F отрисован в третьей колонке и четвёртой строке (сдвиг +1); Raider (10,10) не отрисован, так как сравнение x==pos->x и y==pos->y идёт в 0-based. | ISSUE-002 | `evidence/2026-11-15/TC-UNI-07/` |
| TC-UNI-08 | P1 | **PASS** | A/I | UUID генерируются stduuid; после размещения юнит удалён из пула и добавлен в мир; автотесты и JSON подтверждают ровно один контейнер. | — | `evidence/2026-11-15/TC-UNI-08/` |
| TC-MAP-01 | P1 | **PASS** | M | В логе MAP RESIZED TO 20x15; повторный диалог показывает Current Map: Deafult Map [20x15]. | — | `evidence/2026-11-15/TC-MAP-01/` |
| TC-MAP-02 | P0 | **FAIL** | M/I | 0 отклоняется; 201 принимается; 2abc превращается в 2; 40000 сужается short до -25536 (видно в повторном диалоге). Верхней границы и строгого разбора нет. | ISSUE-003 | `evidence/2026-11-15/TC-MAP-02/` |
| TC-MAP-03 | P0 | **FAIL** | M/I | Карта становится 5×5, юнит остаётся в units_in_world с (10,10), в HUD отображается, но на сетке не рисуется; map.id при resize также создаётся заново. | ISSUE-004 | `evidence/2026-11-15/TC-MAP-03/` |
| TC-INV-01 | P1 | **PASS** | M/A | В логе SUCCESSFULLY MOVED ITEM 'Sword' TO Scout'S INVENTORY; в alpha.json Sword только в inventory; id предмета инвентаря сохраняется при загрузке. | — | `evidence/2026-11-15/TC-INV-01/` |
| TC-INV-02 | P1 | **FAIL** | M/I | Список получателей строится только из unit_pool; после размещения пул пуст, выводится WARN UNIT POOL IS EMPTY; выдать предмет нельзя. | ISSUE-011 | `evidence/2026-11-15/TC-INV-02/` |
| TC-INV-03 | P1 | **PASS** | M/I | При пустом item_pool — WARNING ITEM POOL IS EMPTY; при пустом unit_pool — WARNING UNIT POOL IS EMPTY; изменений нет. | — | `evidence/2026-11-15/TC-INV-03/` |
| TC-INV-04 | P2 | **PASS** | M/A | В saved_full.json unit_pool[0].inventory содержит 100 элементов; первый inv-000, последний inv-099; порядок и атрибуты совпадают. | — | `evidence/2026-11-15/TC-INV-04/` |
| TC-SER-01 | P0 | **PASS** | M/I | Для непустого проекта файл содержит project_name, map, available_*_types, unit_pool, item_pool, units_in_world, pos и inventory с UUID. Пустые коллекции проверяются в TC-SER-07. | — | `evidence/2026-11-15/TC-SER-01/` |
| TC-SER-02 | P1 | **FAIL** | M/I | Перезапись и создание работают, .json добавляется; пустое имя не создаёт файл, но и не показывает ошибку — Enter просто игнорируется, диалог остаётся. | ISSUE-014 | `evidence/2026-11-15/TC-SER-02/` |
| TC-SER-03 | P0 | **FAIL** | M/I | Сначала ERROR FAILED TO OPEN FILE FOR SAVING; после закрытия модалки в лог пишется PROJECT SUCCESSFULLY SAVED TO: saves/missing/project.json, хотя файла нет. Запись идёт напрямую ofstream без temp и rename. | ISSUE-007 | `evidence/2026-11-15/TC-SER-03/` |
| TC-SER-04 | P0 | **FAIL** | M/I | Создан /tmp/opencode/tge/defect_traversal/evil.json вне saves/; в лог записано PROJECT SAVED TO saves/../evil.json. Абсолютный путь также принимается через fs::path(save_folder_) / name. | ISSUE-009 | `evidence/2026-11-15/TC-SER-04/` |
| TC-SER-05 | P0 | **FAIL** | M/I | UUID юнитов, позиция (2,3) и 100 inventory UUID сохранены; map.id заменён новым, каталоги сброшены до ENEMY/FRIEND и WEAPON/POTION, item_pool UUID заменён новым, items_in_world отсутствует, schema_version нет. | ISSUE-008 | `evidence/2026-11-15/TC-SER-05/` |
| TC-SER-06 | P1 | **PASS** | M/I | Показан WARNING NO SAVE FILES FOUND; для broken.json — ERROR CRITICAL ERROR DURING LOADING (parse_error.101); после закрытия окна Editor работает, проект прежний. | — | `evidence/2026-11-15/TC-SER-06/` |
| TC-SER-07 | P1 | **FAIL** | M/I | В empty.json нет unit_pool, units_in_world, item_pool и items_in_world; load проходит только потому, что operator[] создаёт null, а range-for по null пуст; схема неполная. | ISSUE-008 | `evidence/2026-11-15/TC-SER-07/` |
| TC-SER-08 | P1 | **PASS** | M/A | В логе PROJECT LOADED FROM FILE. REBOOTING STATE... и EDITOR STATE SUCCESSFULLY RELOADED; открыт Editor; загруженные юниты доступны, старый пул заменён. | — | `evidence/2026-11-15/TC-SER-08/` |
| TC-RT-01 | P0 | **PASS** | M/A | В логе PREPARING, ENGINE STARTED, ENGINE IS RUNNNING; карта 10×10 и HUD отрисованы; для пустого мира — NO UNITS PLACED ON MAP; AppLifecycleScenario проходит. | — | `evidence/2026-11-15/TC-RT-01/` |
| TC-RT-02 | P0 | **FAIL** | M/I | Оба юнита есть в HUD; Scout отрисован со сдвигом +1; Raider (10,10) не отрисован, так как цикл x и y идёт 0..9, а сравнение выполняется с 1-based позицией. | ISSUE-002 | `evidence/2026-11-15/TC-RT-02/` |
| TC-RT-03 | P1 | **FAIL** | M/I | Enter только закрывает и заново открывает экран; HUD не содержит счётчика хода, номер не увеличивается; в GameEngine::update нет шага или тика. | ISSUE-012 | `evidence/2026-11-15/TC-RT-03/` |
| TC-RT-04 | P1 | **PASS** | M/A | В логе ENGINE WAS STOPPED, GAME SESSION FINISHED, EDITOR IS RUNNING; открыт Editor; юнит и позиция сохранены; сценарий проходит. | — | `evidence/2026-11-15/TC-RT-04/` |
| TC-RT-05 | P1 | **PASS** | A/I | GameEngineTest.StartsAndStopsFollowingPresenterDecision и AppLifecycleScenario подтверждают остановку и возврат; StateManager::update обрабатывает !isActive(). | — | `evidence/2026-11-15/TC-RT-05/` |
| TC-ST-01 | P0 | **FAIL** | M/I | В логе EXITING APP и PROJECT SAFELY DEALLOCATED, но current_state_ не становится Exit; процесс жив, ps показывает Rs+ и CPU 62,8%, экран заморожен, код возврата не получен. | ISSUE-001 | `evidence/2026-11-15/TC-ST-01/` |
| TC-ST-02 | P0 | **FAIL** | I/M | changeState не валидирует пару состояний; для Exit не выставляет current_state_=Exit; update в Exit пуст, внешний цикл крутится, CPU около 60%; WARN об ignored transition отсутствует. | ISSUE-001 | `evidence/2026-11-15/TC-ST-02/` |
| TC-LOG-01 | P1 | **PASS** | M/I | В логах формат соблюдён; INFO пишется в файл; WARN UNIT POOL IS EMPTY и ERROR FAILED TO PLACE UNIT показаны модально и записаны; дозапись работает. | — | `evidence/2026-11-15/TC-LOG-01/` |
| TC-LOG-02 | P2 | **FAIL** | I/M | LoggerFTXUI::showAlert создаёт новый ScreenInteractive::Fullscreen и вызывает screen.Loop внутри активного экрана; визуально модалка работает, но требование нарушено. | ISSUE-015 | `evidence/2026-11-15/TC-LOG-02/` |

## 2. Сводка по приоритетам

| Приоритет | Запланировано | PASS | FAIL | PASS, % |
|:---:|---:|---:|---:|---:|
| P0 | 14 | 5 | 9 | 35,7% |
| P1 | 21 | 13 | 8 | 61,9% |
| P2 | 3 | 1 | 2 | 33,3% |
| **Итого** | **38** | **19** | **19** | **50,0%** |

## 3. Метрики

| Метрика | Формула | Цель | Факт | Вывод |
|---|---|---|---|---|
| Выполнение | `EXECUTED / PLANNED × 100%` | 100% | 38/38 = 100% | Достигнуто |
| Общий PASS | `PASS / EXECUTED × 100%` | ≥ 90% | 19/38 = 50,0% | Не достигнуто |
| PASS P0 | `PASS_P0 / EXECUTED_P0 × 100%` | 100% | 5/14 = 35,7% | Не достигнуто |
| PASS P1 | `PASS_P1 / EXECUTED_P1 × 100%` | ≥ 95% | 13/21 = 61,9% | Не достигнуто |
| Покрытие FR | `COVERED_FR / 42 × 100%` | 100% для P0/P1 | 42/42 = 100% | Достигнуто |
| Покрытие строк | `COVERED_LINES / INSTRUMENTED_LINES × 100%` | ≥ 70% | 269/334 = 80,5% | Достигнуто |
| Закрытие Critical | `CLOSED_CRITICAL / FOUND_CRITICAL × 100%` | 100% до релиза | 0/1 = 0% | Не достигнуто |
| Закрытие High | `CLOSED_HIGH / FOUND_HIGH × 100%` | 100% до релиза | 0/8 = 0% | Не достигнуто |
| Закрытие Medium | `CLOSED_MEDIUM / FOUND_MEDIUM × 100%` | справочно | 0/3 = 0% | Не достигнуто |
| Закрытие Low | `CLOSED_LOW / FOUND_LOW × 100%` | справочно | 0/3 = 0% | Не достигнуто |
| Закрытие Critical/High | `CLOSED / FOUND × 100%` | 100% до релиза | 0/9 = 0% | Не достигнуто |
| Плотность дефектов | `FOUND / PLANNED_CASES` | справочно | 15/38 = 0,39 | — |

## 4. Дефекты

| ID | Важность | Срочность | Кратко | Статус |
|---|---|---|---|---|
| ISSUE-001 | Critical | Немедленно | Exit App/Esc не завершает приложение, busy-loop | Open |
| ISSUE-002 | High | Высокая | Сдвиг координат и невидимые юниты | Open |
| ISSUE-003 | High | Высокая | Нет строгой валидации и верхней границы чисел | Open |
| ISSUE-004 | High | Высокая | Resize оставляет юнитов за границами | Open |
| ISSUE-005 | High | Высокая | q/Q нельзя ввести в текстовые поля | Open |
| ISSUE-006 | High | Высокая | Esc в меню запускает Exit App | Open |
| ISSUE-007 | High | Высокая | Ложный успех сохранения, запись не атомарна | Open |
| ISSUE-008 | High | Высокая | Round-trip теряет map.id, UUID предметов, каталоги, items_in_world | Open |
| ISSUE-009 | High | Немедленно | Path traversal и абсолютные пути при сохранении | Open |
| ISSUE-010 | Medium | Средняя | Нет валидации имён (пустые, пробельные, >64) | Open |
| ISSUE-011 | Medium | Средняя | Размещённый юнит недоступен как получатель предмета | Open |
| ISSUE-012 | Medium | Средняя | Enter в runtime не выполняет шаг и не считает ходы | Open |
| ISSUE-013 | Low | Низкая | Нет UI добавления пользовательских типов | Open |
| ISSUE-014 | Low | Низкая | Пустое имя файла сохраняется без видимой ошибки | Open |
| ISSUE-015 | Low | Низкая | Логгер открывает вложенный ScreenInteractive::Fullscreen | Open |

## 5. Вывод

- Основные пользовательские сценарии частично работоспособны: создание сущностей, размещение, занятая клетка, выдача предмета в пуле, runtime, сохранение непустого проекта.
- Блокирующие проблемы: зависание выхода, потеря идентичности при round-trip, path traversal, ложный успех сохранения.
- Высокоприоритетные требования покрыты тест-кейсами на 100%, но фактический PASS P0/P1 не соответствует критериям релиза.
- Для повторного прогона использовать `evidence/2026-11-15/tools/terminal_capture.py` и команды из `docs/test_plan.md`.

## 6. Формат доказательств

Каталог: `evidence/2026-11-15/<TC-ID>/`.

| Файл | Содержимое |
|---|---|
| `result.md` | ID, статус, метод, требование, ожидаемо/фактически, дефект |
| `NN-*.png` | PNG-рендер реального терминального экрана после шага `NN` |
| `NN-*.txt` | Текстовый снимок того же экрана |
| `app.log` | Копия `logs/app.log` на момент проверки |
| `*.json` | Сохранённый проект/фикстура |
| `process.txt` | Состояние процесса и CPU для дефектов выхода |
| `_summary/ctest.log`, `gtest.xml` | Результаты автотестов |

PNG являются рендерами реального PTY-вывода 80×24, а не системными скриншотами окна терминала. Для живого снимка запустите приложение в терминале 80×24 и повторите шаги из `result.md`.