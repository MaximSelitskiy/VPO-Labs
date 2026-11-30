# Отчёт по безопасности — OptimusPrime IGI/LR5

Дата прогона: 16.11.2026 13:11 · стенд: `http://127.0.0.1:8001` · БД: `/home/maxich-prime/Programming/VPO/OptimusPrime/IGI/LR5/lab4/db/api_test.sqlite3` (изолированная копия)

## Область и методика

Проверялись доступность защищённых разделов без авторизации и с правами обычного пользователя, IDOR в корзине, изменение состояния через GET, утечка отладочной информации, заголовки безопасности и cookie, публичность JSON-эндпоинта и конфигурация логирования. Использовались HTTP-запросы `requests` к тестовому серверу `lab4.settings_test`; состояние БД проверялось через Django ORM. Рабочая `db.sqlite3` не изменялась.

Ограничения: это не полный пентест; не проверялись SQL-инъекции, хранимый XSS, подбор паролей, конфигурация веб-сервера и production-инфраструктура. Тестовый сервер запущен с `DEBUG=True` и по HTTP, что само по себе отличается от production.

## Сводка проверок

| Проверка | Результат | Детали |
|---|---|---|
| Доступ без авторизации: /profile/ | ✅ PASS | HTTP 302, Location=/login/?next=/profile/ |
| Доступ без авторизации: /panel/ | ✅ PASS | HTTP 302, Location=/login/?next=/panel/ |
| Доступ без авторизации: /stats/ | ✅ PASS | HTTP 302, Location=/login/?next=/stats/ |
| Доступ без авторизации: /employee-panel/ | ✅ PASS | HTTP 302, Location=/login/?next=/employee-panel/ |
| Доступ без авторизации: /control-panel/ | ✅ PASS | HTTP 302, Location=/login/?next=/control-panel/ |
| Авторизация: вход sec_attacker | ✅ PASS | HTTP 302 → /profile/ |
| Доступ обычного пользователя к админ-разделам: /panel/ | ✅ PASS | HTTP 302, Location=/login/?next=/panel/ |
| Доступ обычного пользователя к админ-разделам: поведение 302 вместо 403 | ℹ️ INFO | аутентифицированный пользователь перенаправляется на /login/, а не получает 403 |
| Доступ обычного пользователя к админ-разделам: /stats/ | ✅ PASS | HTTP 302, Location=/login/?next=/stats/ |
| Доступ обычного пользователя к админ-разделам: /control-panel/ | ✅ PASS | HTTP 302, Location=/login/?next=/control-panel/ |
| Доступ обычного пользователя к админ-разделам: /admin/ | ✅ PASS | HTTP 302, Location=/admin/login/?next=/admin/ |
| IDOR корзины: анонимное GET-удаление чужой позиции | ❌ FAIL | HTTP 500; позиция id=14 удалена |
| IDOR корзины: чужой пользователь меняет количество | ❌ FAIL | HTTP 500; quantity=2 (ожидалось 1 у владельца) |
| Изменение состояния через GET (CSRF): GET /cart/add/7/ без CSRF-токена | ❌ FAIL | HTTP 500; позиций в БД: 6 → 7 (в новой анонимной корзине: 1) |
| Изменение состояния через GET (CSRF): GET /admin-panel/delete/.../ (товар SEC Delete Me) | ❌ FAIL | HTTP 302; товар удалён |
| Утечка отладочной информации: GET /checkout/ при DEBUG=True | ❌ FAIL | HTTP 500=True, Traceback=True, абсолютный путь=True, фрагмент SECRET_KEY=False, DEBUG=True=True |
| Заголовки безопасности: GET / | ℹ️ INFO | Content-Security-Policy=—; Strict-Transport-Security=—; X-Content-Type-Options=nosniff; X-Frame-Options=DENY; Referrer-Policy=same-origin; Permissions-Policy=— |
| Заголовки безопасности: отсутствующие заголовки | ❌ FAIL | Content-Security-Policy, Strict-Transport-Security, Permissions-Policy |
| Cookie: флаги sessionid при входе | ❌ FAIL | sessionid=uvbvcye77xhxktu2spv9wnzanbafgbwx; expires=Mon, 30 Nov 2026 10:11:13 GMT; HttpOnly; Max-Age=1209600; Path=/; SameSite=Lax |
| Cookie: флаги csrftoken при входе | ℹ️ INFO | csrftoken=g5LVOnMFhDrKTpG1d5COMBG0qvppUZVn; expires=Mon, 15 Nov 2027 10:11:13 GMT; Max-Age=31449600; Path=/; SameSite=Lax |
| Публичный JSON-эндпоинт: POST /contacts/ без авторизации создаёт сотрудника | ❌ FAIL | HTTP 200; сотрудников было 16, создан=True |
| Логирование: конфигурация LOGGING | ℹ️ INFO | handlers=['console'], файловых handlers=0; delivery_debug.log в settings.py не упоминается |
| Логирование: события безопасности | ❌ FAIL | только console-вывод; нет логирования входов, смены пароля, удаления объектов и ошибок доступа |

## Найденные проблемы

### S-01 · Высокая · DEBUG=True: публичная выдача traceback, путей и фрагментов кода

**Где:** core/settings.py; любая необработанная ошибка (например, GET /checkout/)

**Подтверждение:** GET /checkout/ → HTTP 500, в HTML присутствуют Traceback/NoReverseMatch, абсолютный путь проекта и значения настроек; SECRET_KEY маскируется Django.

**Влияние:** Раскрывает структуру проекта, версии, имена файлов и внутреннюю логику; облегчает подготовку атаки.

**Рекомендация:** DEBUG=False в рабочей конфигурации, отдельный шаблон 500, ALLOWED_HOSTS с явным списком доменов.

### S-02 · Высокая · IDOR в корзине: изменение и удаление чужой позиции по id

**Где:** mainapp/views.py: update_cart(), remove_from_cart()

**Подтверждение:** Анонимное GET /cart/remove/<id>/ удалило позицию пользователя-жертвы; другой пользователь через POST /cart/update/<id>/ изменил quantity с 1 на 2. Оба запроса завершились 500 из-за NoReverseMatch, но состояние БД изменилось.

**Влияние:** Любой посетитель может удалить или изменить содержимое чужой корзины, подбирая последовательные id.

**Рекомендация:** Искать объект только внутри корзины текущего пользователя (CartItem.objects.get(id=item_id, cart=get_cart(request))), при несовпадении — 404/403; мутации выполнять только POST с CSRF.

### S-03 · Высокая · Изменение состояния через GET (CSRF-триггер)

**Где:** mainapp/views.py: add_to_cart(), remove_from_cart(), admin_delete_view(), make_user_employee()

**Подтверждение:** GET /cart/add/7/ без CSRF-токена создал CartItem (HTTP 500, но запись в БД появилась); GET /admin-panel/delete/product/<id>/ под суперпользователем удалил товар (HTTP 302).

**Влияние:** Действия, меняющие данные, можно инициировать ссылкой, картинкой или iframe с чужого сайта; CSRF-токен для GET не проверяется.

**Рекомендация:** Разрешить мутации только методом POST (require_POST), проверять CSRF; для опасных действий использовать подтверждение и POST-формы.

### S-04 · Средняя · Публичное создание сотрудника через POST /contacts/

**Где:** mainapp/views.py: contacts_view()

**Подтверждение:** Запрос без авторизации (только с CSRF-токеном) создал Employee и вернул 200. CSRF-токен доступен любому анонимному посетителю через GET /contacts/.

**Влияние:** Любой может добавлять записи и загружать файлы, загрязняя данные и расходуя дисковое пространство.

**Рекомендация:** Ограничить создание сотрудников staff/superuser-проверкой; для публичной формы использовать отдельную модель обращений с модерацией и ограничениями загрузки.

### S-05 · Средняя · Небезопасная конфигурация: SECRET_KEY в коде, ALLOWED_HOSTS=['*'], доверие wildcard-домену

**Где:** core/settings.py

**Подтверждение:** SECRET_KEY захардкожен; ALLOWED_HOSTS=['*']; CSRF_TRUSTED_ORIGINS=['https://*.loca.lt'].

**Влияние:** Компрометация ключа позволяет подделывать подписанные данные и сессии; wildcard-хост и доверие всему домену loca.lt расширяют поверхность атаки.

**Рекомендация:** Хранить SECRET_KEY в переменных окружения; задать конкретные ALLOWED_HOSTS и точные CSRF_TRUSTED_ORIGINS.

### S-06 · Средняя · Неполные заголовки безопасности и cookie без Secure

**Где:** core/settings.py, ответы приложения

**Подтверждение:** Присутствуют X-Content-Type-Options=nosniff, X-Frame-Options=DENY, Referrer-Policy=same-origin. Отсутствуют Content-Security-Policy, Strict-Transport-Security, Permissions-Policy. sessionid: HttpOnly, SameSite=Lax, без Secure; csrftoken без Secure.

**Влияние:** Нет защиты от внедрения сторонних скриптов (CSP), принудительного HTTPS (HSTS) и ограничения API браузера; cookie может уйти по HTTP.

**Рекомендация:** Включить SECURE_SSL_REDIRECT, SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE, SECURE_HSTS_SECONDS; добавить CSP и Permissions-Policy на уровне middleware/сервера.

### S-07 · Низкая · Логирование не покрывает события безопасности

**Где:** core/settings.py (LOGGING), mainapp/views.py

**Подтверждение:** Единственный handler — console; файловых handlers нет; delivery_debug.log в настройках не используется. В коде 3 вызова logger (ошибки внешних API и одно info-сообщение); входы, неудачные попытки, удаления и отказы доступа не логируются.

**Влияние:** Инциденты не фиксируются, расследование и мониторинг затруднены.

**Рекомендация:** Добавить файловый/централизованный handler, логировать аутентификацию, изменения объектов и отказы; не писать пароли, токены и лишние ПДн.

### S-08 · Информационная · Аутентифицированный пользователь получает 302 на /login/ вместо 403

**Где:** mainapp/views.py: user_passes_test в admin-разделах

**Подтверждение:** Для обычного пользователя /panel/, /stats/, /control-panel/ возвращают 302 на /login/?next=..., а не 403.

**Влияние:** Доступ фактически закрыт, но поведение сбивает с толку и не даёт явного сигнала об отказе в правах.

**Рекомендация:** Возвращать 403 (PermissionDenied) для аутентифицированных пользователей без прав или собственный шаблон отказа.

## Что работает корректно

- Закрытые разделы (`/profile/`, `/panel/`, `/stats/`, `/employee-panel/`, `/control-panel/`, `/admin/`) недоступны без авторизации: 302 на страницу входа.
- Обычный пользователь не получает доступ к суперпользовательским разделам.
- POST-запросы без CSRF-токена отклоняются с 403 (`/login/`, `/contacts/`).
- Django маскирует `SECRET_KEY` на отладочной странице; утечки ключа не обнаружено.
- Присутствуют `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`; `sessionid` имеет `HttpOnly` и `SameSite=Lax`.

## Приоритет исправлений

1. S-01 и S-02 — немедленно: отключить DEBUG и закрыть IDOR корзины.
2. S-03 и S-04 — закрыть мутации через GET и авторизовать создание сотрудников.
3. S-05 и S-06 — вынести секреты в окружение, включить HTTPS-флаги и CSP/HSTS.
4. S-07 и S-08 — настроить журналирование и корректные ответы 403.

Артефакты: `lab4/security/check_security.py`, `lab4/reports/security-results.json`, `lab4/reports/security-debug-500.html`.
