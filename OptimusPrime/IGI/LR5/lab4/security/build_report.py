"""Build lab4/reports/security-report.md from security-results.json."""
import json
from datetime import datetime
from pathlib import Path

LAB4 = Path(__file__).resolve().parents[1]
REPORTS = LAB4 / "reports"

FINDINGS = [
    {
        "id": "S-01",
        "severity": "Высокая",
        "title": "DEBUG=True: публичная выдача traceback, путей и фрагментов кода",
        "where": "core/settings.py; любая необработанная ошибка (например, GET /checkout/)",
        "evidence": "GET /checkout/ → HTTP 500, в HTML присутствуют Traceback/NoReverseMatch, "
        "абсолютный путь проекта и значения настроек; SECRET_KEY маскируется Django.",
        "impact": "Раскрывает структуру проекта, версии, имена файлов и внутреннюю логику; "
        "облегчает подготовку атаки.",
        "fix": "DEBUG=False в рабочей конфигурации, отдельный шаблон 500, ALLOWED_HOSTS "
        "с явным списком доменов.",
    },
    {
        "id": "S-02",
        "severity": "Высокая",
        "title": "IDOR в корзине: изменение и удаление чужой позиции по id",
        "where": "mainapp/views.py: update_cart(), remove_from_cart()",
        "evidence": "Анонимное GET /cart/remove/<id>/ удалило позицию пользователя-жертвы; "
        "другой пользователь через POST /cart/update/<id>/ изменил quantity с 1 на 2. "
        "Оба запроса завершились 500 из-за NoReverseMatch, но состояние БД изменилось.",
        "impact": "Любой посетитель может удалить или изменить содержимое чужой корзины, "
        "подбирая последовательные id.",
        "fix": "Искать объект только внутри корзины текущего пользователя "
        "(CartItem.objects.get(id=item_id, cart=get_cart(request))), при несовпадении — 404/403; "
        "мутации выполнять только POST с CSRF.",
    },
    {
        "id": "S-03",
        "severity": "Высокая",
        "title": "Изменение состояния через GET (CSRF-триггер)",
        "where": "mainapp/views.py: add_to_cart(), remove_from_cart(), admin_delete_view(), "
        "make_user_employee()",
        "evidence": "GET /cart/add/7/ без CSRF-токена создал CartItem (HTTP 500, но запись в БД "
        "появилась); GET /admin-panel/delete/product/<id>/ под суперпользователем удалил товар "
        "(HTTP 302).",
        "impact": "Действия, меняющие данные, можно инициировать ссылкой, картинкой или "
        "iframe с чужого сайта; CSRF-токен для GET не проверяется.",
        "fix": "Разрешить мутации только методом POST (require_POST), проверять CSRF; "
        "для опасных действий использовать подтверждение и POST-формы.",
    },
    {
        "id": "S-04",
        "severity": "Средняя",
        "title": "Публичное создание сотрудника через POST /contacts/",
        "where": "mainapp/views.py: contacts_view()",
        "evidence": "Запрос без авторизации (только с CSRF-токеном) создал Employee и вернул 200. "
        "CSRF-токен доступен любому анонимному посетителю через GET /contacts/.",
        "impact": "Любой может добавлять записи и загружать файлы, загрязняя данные и "
        "расходуя дисковое пространство.",
        "fix": "Ограничить создание сотрудников staff/superuser-проверкой; для публичной формы "
        "использовать отдельную модель обращений с модерацией и ограничениями загрузки.",
    },
    {
        "id": "S-05",
        "severity": "Средняя",
        "title": "Небезопасная конфигурация: SECRET_KEY в коде, ALLOWED_HOSTS=['*'], "
        "доверие wildcard-домену",
        "where": "core/settings.py",
        "evidence": "SECRET_KEY захардкожен; ALLOWED_HOSTS=['*']; "
        "CSRF_TRUSTED_ORIGINS=['https://*.loca.lt'].",
        "impact": "Компрометация ключа позволяет подделывать подписанные данные и сессии; "
        "wildcard-хост и доверие всему домену loca.lt расширяют поверхность атаки.",
        "fix": "Хранить SECRET_KEY в переменных окружения; задать конкретные ALLOWED_HOSTS "
        "и точные CSRF_TRUSTED_ORIGINS.",
    },
    {
        "id": "S-06",
        "severity": "Средняя",
        "title": "Неполные заголовки безопасности и cookie без Secure",
        "where": "core/settings.py, ответы приложения",
        "evidence": "Присутствуют X-Content-Type-Options=nosniff, X-Frame-Options=DENY, "
        "Referrer-Policy=same-origin. Отсутствуют Content-Security-Policy, "
        "Strict-Transport-Security, Permissions-Policy. sessionid: HttpOnly, SameSite=Lax, "
        "без Secure; csrftoken без Secure.",
        "impact": "Нет защиты от внедрения сторонних скриптов (CSP), принудительного HTTPS "
        "(HSTS) и ограничения API браузера; cookie может уйти по HTTP.",
        "fix": "Включить SECURE_SSL_REDIRECT, SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE, "
        "SECURE_HSTS_SECONDS; добавить CSP и Permissions-Policy на уровне middleware/сервера.",
    },
    {
        "id": "S-07",
        "severity": "Низкая",
        "title": "Логирование не покрывает события безопасности",
        "where": "core/settings.py (LOGGING), mainapp/views.py",
        "evidence": "Единственный handler — console; файловых handlers нет; delivery_debug.log "
        "в настройках не используется. В коде 3 вызова logger (ошибки внешних API и одно "
        "info-сообщение); входы, неудачные попытки, удаления и отказы доступа не логируются.",
        "impact": "Инциденты не фиксируются, расследование и мониторинг затруднены.",
        "fix": "Добавить файловый/централизованный handler, логировать аутентификацию, "
        "изменения объектов и отказы; не писать пароли, токены и лишние ПДн.",
    },
    {
        "id": "S-08",
        "severity": "Информационная",
        "title": "Аутентифицированный пользователь получает 302 на /login/ вместо 403",
        "where": "mainapp/views.py: user_passes_test в admin-разделах",
        "evidence": "Для обычного пользователя /panel/, /stats/, /control-panel/ возвращают 302 "
        "на /login/?next=..., а не 403.",
        "impact": "Доступ фактически закрыт, но поведение сбивает с толку и не даёт явного "
        "сигнала об отказе в правах.",
        "fix": "Возвращать 403 (PermissionDenied) для аутентифицированных пользователей без прав "
        "или собственный шаблон отказа.",
    },
]


def build():
    data = json.loads((REPORTS / "security-results.json").read_text(encoding="utf-8"))
    results = data["results"]
    generated = datetime.fromisoformat(data["generated_at"]).strftime("%d.%m.%Y %H:%M")

    lines = [
        "# Отчёт по безопасности — OptimusPrime IGI/LR5",
        "",
        f"Дата прогона: {generated} · стенд: `{data['base_url']}` · "
        f"БД: `{data['database']}` (изолированная копия)",
        "",
        "## Область и методика",
        "",
        "Проверялись доступность защищённых разделов без авторизации и с правами обычного "
        "пользователя, IDOR в корзине, изменение состояния через GET, утечка отладочной "
        "информации, заголовки безопасности и cookie, публичность JSON-эндпоинта и "
        "конфигурация логирования. Использовались HTTP-запросы `requests` к тестовому серверу "
        "`lab4.settings_test`; состояние БД проверялось через Django ORM. Рабочая "
        "`db.sqlite3` не изменялась.",
        "",
        "Ограничения: это не полный пентест; не проверялись SQL-инъекции, хранимый XSS, "
        "подбор паролей, конфигурация веб-сервера и production-инфраструктура. Тестовый сервер "
        "запущен с `DEBUG=True` и по HTTP, что само по себе отличается от production.",
        "",
        "## Сводка проверок",
        "",
        "| Проверка | Результат | Детали |",
        "|---|---|---|",
    ]

    icons = {"PASS": "✅ PASS", "FAIL": "❌ FAIL", "INFO": "ℹ️ INFO"}
    for result in results:
        detail = result["detail"].replace("|", "\\|")
        lines.append(
            f"| {result['section']}: {result['name']} | "
            f"{icons.get(result['status'], result['status'])} | {detail} |"
        )

    lines.extend(
        [
            "",
            "## Найденные проблемы",
            "",
        ]
    )
    for finding in FINDINGS:
        lines.extend(
            [
                f"### {finding['id']} · {finding['severity']} · {finding['title']}",
                "",
                f"**Где:** {finding['where']}",
                "",
                f"**Подтверждение:** {finding['evidence']}",
                "",
                f"**Влияние:** {finding['impact']}",
                "",
                f"**Рекомендация:** {finding['fix']}",
                "",
            ]
        )

    lines.extend(
        [
            "## Что работает корректно",
            "",
            "- Закрытые разделы (`/profile/`, `/panel/`, `/stats/`, `/employee-panel/`, "
            "`/control-panel/`, `/admin/`) недоступны без авторизации: 302 на страницу входа.",
            "- Обычный пользователь не получает доступ к суперпользовательским разделам.",
            "- POST-запросы без CSRF-токена отклоняются с 403 (`/login/`, `/contacts/`).",
            "- Django маскирует `SECRET_KEY` на отладочной странице; утечки ключа не обнаружено.",
            "- Присутствуют `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, "
            "`Referrer-Policy: same-origin`; `sessionid` имеет `HttpOnly` и `SameSite=Lax`.",
            "",
            "## Приоритет исправлений",
            "",
            "1. S-01 и S-02 — немедленно: отключить DEBUG и закрыть IDOR корзины.",
            "2. S-03 и S-04 — закрыть мутации через GET и авторизовать создание сотрудников.",
            "3. S-05 и S-06 — вынести секреты в окружение, включить HTTPS-флаги и CSP/HSTS.",
            "4. S-07 и S-08 — настроить журналирование и корректные ответы 403.",
            "",
            "Артефакты: `lab4/security/check_security.py`, "
            "`lab4/reports/security-results.json`, "
            "`lab4/reports/security-debug-500.html`.",
            "",
        ]
    )

    target = REPORTS / "security-report.md"
    target.write_text("\n".join(lines), encoding="utf-8")
    print(f"written {target}")


if __name__ == "__main__":
    build()
