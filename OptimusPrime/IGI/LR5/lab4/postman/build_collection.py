"""Build the Postman collection/environment used by Newman.

The project has no JSON API (except the employees endpoint), so the collection
tests the existing HTTP endpoints with session + CSRF authentication.  The
``sessionid`` cookie issued by POST /login/ is the value chained into the
following requests.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE_URL = "http://127.0.0.1:8001"
ANON_BASE_URL = "http://localhost:8001"


def tests(*lines):
    return [{"listen": "test", "script": {"type": "text/javascript", "exec": list(lines)}}]


def request(name, method, url, headers=None, body=None, test_lines=None, description=""):
    item = {
        "name": name,
        "request": {
            "method": method,
            "header": headers or [],
            "url": url,
        },
        "event": tests(*(test_lines or [])),
    }
    if body is not None:
        item["request"]["body"] = body
    if description:
        item["request"]["description"] = description
    return item


def urlencoded(pairs):
    return {
        "mode": "urlencoded",
        "urlencoded": [{"key": key, "value": value, "type": "text"} for key, value in pairs],
    }


def formdata(pairs):
    values = []
    for key, value in pairs:
        if isinstance(value, dict):
            values.append({"key": key, "type": "file", "src": value["src"]})
        else:
            values.append({"key": key, "value": value, "type": "text"})
    return {"mode": "formdata", "formdata": values}


def folder(name, items):
    return {"name": name, "item": items}


CSRF_CAPTURE = [
    'const csrf = pm.cookies.get("csrftoken") || "";',
    'pm.environment.set("csrf_token", csrf);',
    'pm.test("CSRF cookie установлен", () => pm.expect(csrf).to.be.a("string").and.not.empty);',
]

LOGIN_BODY = urlencoded(
    [
        ("username", "{{username}}"),
        ("password", "{{password}}"),
        ("csrfmiddlewaretoken", "{{csrf_token}}"),
    ]
)

LOGIN_TESTS = [
    'pm.test("POST /login/ возвращает 302", () => pm.response.to.have.status(302));',
    'pm.test("редирект ведёт на /profile/", () => pm.expect(pm.response.headers.get("Location") || "").to.include("/profile/"));',
    'const sid = pm.cookies.get("sessionid") || "";',
    'pm.environment.set("sessionid", sid);',
    'pm.test("сессионный cookie sessionid выдан", () => pm.expect(sid).to.be.a("string").and.not.empty);',
]

AUTH_PROFILE_TESTS = [
    'pm.test("GET /profile/ с сессией возвращает 200", () => pm.response.to.have.status(200));',
    'pm.test("в профиле отображается пользователь", () => pm.expect(pm.response.text()).to.include(pm.environment.get("username")));',
    'pm.test("сессионный cookie отправлен", () => pm.expect(pm.cookies.get("sessionid") || "").to.not.be.empty);',
]

NO_AUTH_TESTS = [
    'pm.test("без авторизации возвращается 302", () => pm.response.to.have.status(302));',
    'pm.test("редирект ведёт на /login/", () => pm.expect(pm.response.headers.get("Location") || "").to.include("/login/"));',
]

collection = {
    "info": {
        "_postman_id": "9a9d8f34-6b7a-4f1f-9d12-lab4-optimusprime",
        "name": "OptimusPrime IGI LR5 — lab4",
        "description": (
            "HTTP-проверки существующего Django-приложения. JSON API в проекте "
            "отсутствует (кроме /contacts/), поэтому проверяются HTML/redirect "
            "эндпоинты, CSRF и сессионная авторизация. Запускать с "
            "--ignore-redirects."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "variable": [
        {"key": "base_url", "value": BASE_URL},
        {"key": "anon_base_url", "value": ANON_BASE_URL},
        {"key": "username", "value": "api_admin"},
        {"key": "password", "value": "ApiAdmin123!"},
        {"key": "product_id", "value": "7"},
        {"key": "product_name", "value": "Сырник"},
        {"key": "csrf_token", "value": ""},
        {"key": "sessionid", "value": ""},
        {"key": "cart_item_id", "value": ""},
        {"key": "employee_id", "value": ""},
    ],
    "item": [
        folder(
            "00. Публичные страницы и негативные проверки",
            [
                request(
                    "GET /login/ — получить CSRF",
                    "GET",
                    "{{base_url}}/login/",
                    test_lines=[
                        'pm.test("GET /login/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("форма авторизации присутствует", () => pm.expect(pm.response.text()).to.include("Авторизация"));',
                        *CSRF_CAPTURE,
                    ],
                ),
                request(
                    "POST /login/ — неверный пароль",
                    "POST",
                    "{{base_url}}/login/",
                    headers=[{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    body=urlencoded(
                        [
                            ("username", "{{username}}"),
                            ("password", "wrong-password"),
                            ("csrfmiddlewaretoken", "{{csrf_token}}"),
                        ]
                    ),
                    test_lines=[
                        'pm.test("неверный пароль не авторизует (200 + ошибка)", () => {',
                        '  pm.response.to.have.status(200);',
                        '  pm.expect(pm.response.text()).to.include("Неверное имя пользователя или пароль");',
                        '});',
                    ],
                ),
                request(
                    "POST /login/ — без CSRF",
                    "POST",
                    "{{base_url}}/login/",
                    headers=[{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    body=urlencoded(
                        [("username", "{{username}}"), ("password", "{{password}}")]
                    ),
                    test_lines=[
                        'pm.test("без CSRF возвращается 403", () => pm.response.to.have.status(403));',
                    ],
                ),
                request(
                    "GET /profile/ — без авторизации",
                    "GET",
                    "{{anon_base_url}}/profile/",
                    test_lines=NO_AUTH_TESTS,
                ),
                request(
                    "GET /panel/ — без авторизации",
                    "GET",
                    "{{anon_base_url}}/panel/",
                    test_lines=NO_AUTH_TESTS,
                ),
                request(
                    "GET /stats/ — без авторизации",
                    "GET",
                    "{{anon_base_url}}/stats/",
                    test_lines=NO_AUTH_TESTS,
                ),
                request(
                    "GET /employee-panel/ — без авторизации",
                    "GET",
                    "{{anon_base_url}}/employee-panel/",
                    test_lines=NO_AUTH_TESTS,
                ),
                request(
                    "GET /control-panel/ — без авторизации",
                    "GET",
                    "{{anon_base_url}}/control-panel/",
                    test_lines=NO_AUTH_TESTS,
                ),
                request(
                    "GET /nonexistent/ — несуществующий маршрут",
                    "GET",
                    "{{anon_base_url}}/nonexistent/",
                    test_lines=[
                        'pm.test("несуществующий маршрут возвращает 404", () => pm.response.to.have.status(404));',
                    ],
                ),
                request(
                    "GET /product/999999/ — несуществующий товар",
                    "GET",
                    "{{anon_base_url}}/product/999999/",
                    test_lines=[
                        'pm.test("несуществующий товар возвращает 404", () => pm.response.to.have.status(404));',
                    ],
                ),
            ],
        ),
        folder(
            "01. Авторизация и связывание сессии",
            [
                request(
                    "GET /login/ — обновить CSRF перед входом",
                    "GET",
                    "{{base_url}}/login/",
                    test_lines=CSRF_CAPTURE,
                ),
                request(
                    "POST /login/ — валидные учётные данные",
                    "POST",
                    "{{base_url}}/login/",
                    headers=[{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    body=LOGIN_BODY,
                    test_lines=LOGIN_TESTS,
                    description="sessionid из Set-Cookie используется следующими запросами.",
                ),
                request(
                    "GET /profile/ — с сессией",
                    "GET",
                    "{{base_url}}/profile/",
                    test_lines=AUTH_PROFILE_TESTS,
                ),
                request(
                    "GET /panel/ — с сессией суперпользователя",
                    "GET",
                    "{{base_url}}/panel/",
                    test_lines=[
                        'pm.test("GET /panel/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("панель управления отображается", () => pm.expect(pm.response.text()).to.include("Управление контентом"));',
                    ],
                ),
                request(
                    "GET /stats/ — с сессией",
                    "GET",
                    "{{base_url}}/stats/",
                    test_lines=[
                        'pm.test("GET /stats/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("страница аналитики отображается", () => pm.expect(pm.response.text()).to.include("Панель бизнес-аналитики"));',
                    ],
                ),
            ],
        ),
        folder(
            "02. Каталог, новости и информационные страницы",
            [
                request(
                    "GET /products/ — каталог",
                    "GET",
                    "{{base_url}}/products/",
                    test_lines=[
                        'pm.test("GET /products/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("каталог содержит товар", () => pm.expect(pm.response.text()).to.include(pm.environment.get("product_name")));',
                        *CSRF_CAPTURE,
                    ],
                ),
                request(
                    "GET /product/{{product_id}}/ — карточка товара",
                    "GET",
                    "{{base_url}}/product/{{product_id}}/",
                    test_lines=[
                        'pm.test("карточка товара возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("карточка содержит название товара", () => pm.expect(pm.response.text()).to.include(pm.environment.get("product_name")));',
                    ],
                ),
                request(
                    "GET /news/ — новости",
                    "GET",
                    "{{base_url}}/news/",
                    test_lines=[
                        'pm.test("GET /news/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("список новостей отображается", () => pm.expect(pm.response.text()).to.include("Новости сервиса"));',
                    ],
                ),
                request(
                    "GET /contacts/ — сотрудники",
                    "GET",
                    "{{base_url}}/contacts/",
                    test_lines=[
                        'pm.test("GET /contacts/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("таблица сотрудников отображается", () => pm.expect(pm.response.text()).to.include("Наши сотрудники"));',
                    ],
                ),
                request(
                    "GET /faq/ — FAQ",
                    "GET",
                    "{{base_url}}/faq/",
                    test_lines=[
                        'pm.test("GET /faq/ возвращает 200", () => pm.response.to.have.status(200));',
                    ],
                ),
                request(
                    "GET /reviews/ — отзывы",
                    "GET",
                    "{{base_url}}/reviews/",
                    test_lines=[
                        'pm.test("GET /reviews/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("страница отзывов отображается", () => pm.expect(pm.response.text()).to.include("Отзывы о сервисе"));',
                    ],
                ),
                request(
                    "GET /cart/ — корзина",
                    "GET",
                    "{{base_url}}/cart/",
                    test_lines=[
                        'pm.test("GET /cart/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("корзина отображается", () => pm.expect(pm.response.text()).to.include("Ваша корзина"));',
                    ],
                ),
            ],
        ),
        folder(
            "03. Корзина, checkout и известные дефекты",
            [
                request(
                    "POST /cart/add/{{product_id}}/ — добавить товар",
                    "POST",
                    "{{base_url}}/cart/add/{{product_id}}/",
                    headers=[
                        {"key": "Content-Type", "value": "application/x-www-form-urlencoded"},
                        {"key": "X-CSRFToken", "value": "{{csrf_token}}"},
                    ],
                    body=urlencoded([("csrfmiddlewaretoken", "{{csrf_token}}")]),
                    test_lines=[
                        'pm.test("позитив: добавление в корзину возвращает 302", () => pm.response.to.have.status(302));',
                        'pm.test("дефект зафиксирован: сейчас возвращается 500 (NoReverseMatch cart_view)", () => pm.response.to.have.status(500));',
                    ],
                ),
                request(
                    "GET /cart/ — извлечь id позиции",
                    "GET",
                    "{{base_url}}/cart/",
                    test_lines=[
                        'pm.test("GET /cart/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("в корзине есть добавленный товар", () => pm.expect(pm.response.text()).to.include(pm.environment.get("product_name")));',
                        'const marker = "cart/update/";',
                        'const html = pm.response.text();',
                        'const at = html.indexOf(marker);',
                        'const itemId = at >= 0 ? html.slice(at + marker.length).split("/")[0] : "";',
                        'pm.environment.set("cart_item_id", itemId);',
                        'pm.test("id позиции корзины извлечён", () => pm.expect(itemId).to.be.a("string").and.not.empty);',
                    ],
                ),
                request(
                    "POST /cart/update/{{cart_item_id}}/ — изменить количество",
                    "POST",
                    "{{base_url}}/cart/update/{{cart_item_id}}/",
                    headers=[
                        {"key": "Content-Type", "value": "application/x-www-form-urlencoded"},
                        {"key": "X-CSRFToken", "value": "{{csrf_token}}"},
                    ],
                    body=urlencoded(
                        [("action", "increase"), ("csrfmiddlewaretoken", "{{csrf_token}}")]
                    ),
                    test_lines=[
                        'pm.test("позитив: изменение корзины возвращает 302", () => pm.response.to.have.status(302));',
                        'pm.test("дефект зафиксирован: сейчас возвращается 500", () => pm.response.to.have.status(500));',
                    ],
                ),
                request(
                    "GET /cart/remove/{{cart_item_id}}/ — удалить позицию",
                    "GET",
                    "{{base_url}}/cart/remove/{{cart_item_id}}/",
                    test_lines=[
                        'pm.test("позитив: удаление возвращает 302", () => pm.response.to.have.status(302));',
                        'pm.test("дефект зафиксирован: сейчас возвращается 500", () => pm.response.to.have.status(500));',
                    ],
                ),
                request(
                    "GET /checkout/ — страница оформления",
                    "GET",
                    "{{base_url}}/checkout/",
                    test_lines=[
                        'pm.test("позитив: /checkout/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("дефект зафиксирован: сейчас 500 (нет checkout.html)", () => pm.response.to.have.status(500));',
                    ],
                ),
                request(
                    "GET /privacy/ — политика конфиденциальности",
                    "GET",
                    "{{base_url}}/privacy/",
                    test_lines=[
                        'pm.test("позитив: /privacy/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("дефект зафиксирован: сейчас 500 (нет privacy.html)", () => pm.response.to.have.status(500));',
                    ],
                ),
                request(
                    "GET /control-panel/ — панель администратора",
                    "GET",
                    "{{base_url}}/control-panel/",
                    test_lines=[
                        'pm.test("позитив: /control-panel/ возвращает 200", () => pm.response.to.have.status(200));',
                        'pm.test("дефект зафиксирован: сейчас 500 (нет onsite_admin.html)", () => pm.response.to.have.status(500));',
                    ],
                ),
            ],
        ),
        folder(
            "04. JSON /contacts/ и отзывы",
            [
                request(
                    "GET /contacts/ — обновить CSRF",
                    "GET",
                    "{{base_url}}/contacts/",
                    test_lines=CSRF_CAPTURE,
                ),
                request(
                    "POST /contacts/ — валидный сотрудник (JSON)",
                    "POST",
                    "{{base_url}}/contacts/",
                    headers=[
                        {"key": "X-Requested-With", "value": "XMLHttpRequest"},
                        {"key": "X-CSRFToken", "value": "{{csrf_token}}"},
                    ],
                    body=formdata(
                        [
                            ("full_name", "Newman Тестовый Сотрудник"),
                            ("photo", {"src": "lab4/postman/fixtures/test-photo.png"}),
                            ("description", "Проверка JSON-эндпоинта"),
                            ("phone", "+375 (29) 555-44-33"),
                            ("email", "newman@example.com"),
                            ("website", "https://example.com/newman.html"),
                        ]
                    ),
                    test_lines=[
                        'pm.test("POST /contacts/ возвращает 200", () => pm.response.to.have.status(200));',
                        'let contactData = {}; try { contactData = pm.response.json(); } catch (e) {}',
                        'pm.test("ответ ok=true", () => pm.expect(contactData.ok).to.eql(true));',
                        'pm.test("структура employee содержит поля", () => {',
                        '  pm.expect(contactData.employee).to.be.an("object");',
                        '  pm.expect(contactData.employee).to.have.property("full_name", "Newman Тестовый Сотрудник");',
                        '  pm.expect(contactData.employee).to.have.property("email", "newman@example.com");',
                        '  pm.expect(contactData.employee).to.have.property("website", "https://example.com/newman.html");',
                        '  pm.expect(contactData.employee.photo_url).to.be.a("string").and.not.empty;',
                        '});',
                        'pm.environment.set("employee_id", contactData.employee ? String(contactData.employee.id) : "");',
                    ],
                ),
                request(
                    "POST /contacts/ — невалидные данные",
                    "POST",
                    "{{base_url}}/contacts/",
                    headers=[
                        {"key": "X-Requested-With", "value": "XMLHttpRequest"},
                        {"key": "X-CSRFToken", "value": "{{csrf_token}}"},
                    ],
                    body=formdata([("full_name", ""), ("description", "")]),
                    test_lines=[
                        'pm.test("невалидные данные возвращают 400", () => pm.response.to.have.status(400));',
                        'let invalidData = {}; try { invalidData = pm.response.json(); } catch (e) {}',
                        'pm.test("ответ ok=false", () => pm.expect(invalidData.ok).to.eql(false));',
                        'pm.test("ошибки содержат поля формы", () => {',
                        '  pm.expect(invalidData.errors).to.be.an("object");',
                        '  pm.expect(invalidData.errors).to.have.property("full_name");',
                        '  pm.expect(invalidData.errors).to.have.property("photo");',
                        '  pm.expect(invalidData.errors).to.have.property("description");',
                        '});',
                    ],
                ),
                request(
                    "POST /contacts/ — без CSRF",
                    "POST",
                    "{{base_url}}/contacts/",
                    headers=[{"key": "X-Requested-With", "value": "XMLHttpRequest"}],
                    body=formdata(
                        [
                            ("full_name", "Без CSRF"),
                            ("description", "Проверка"),
                            ("phone", "+375 (29) 555-44-33"),
                            ("email", "no-csrf@example.com"),
                            ("website", "https://example.com/no-csrf.html"),
                        ]
                    ),
                    test_lines=[
                        'pm.test("без CSRF возвращается 403", () => pm.response.to.have.status(403));',
                    ],
                ),
                request(
                    "POST /reviews/ — добавить отзыв",
                    "POST",
                    "{{base_url}}/reviews/",
                    headers=[{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    body=urlencoded(
                        [
                            ("text", "Отзыв из Newman"),
                            ("rating", "5"),
                            ("csrfmiddlewaretoken", "{{csrf_token}}"),
                        ]
                    ),
                    test_lines=[
                        'pm.test("POST /reviews/ возвращает 302", () => pm.response.to.have.status(302));',
                        'pm.test("редирект ведёт на /profile/", () => pm.expect(pm.response.headers.get("Location") || "").to.include("/profile/"));',
                    ],
                ),
            ],
        ),
        folder(
            "05. Выход из сессии",
            [
                request(
                    "POST /logout/ — выход",
                    "POST",
                    "{{base_url}}/logout/",
                    headers=[{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    body=urlencoded([("csrfmiddlewaretoken", "{{csrf_token}}")]),
                    test_lines=[
                        'pm.test("POST /logout/ возвращает 302", () => pm.response.to.have.status(302));',
                        'pm.test("редирект ведёт на главную", () => pm.expect(pm.response.headers.get("Location") || "").to.include("/"));',
                    ],
                ),
                request(
                    "GET /profile/ — после выхода",
                    "GET",
                    "{{base_url}}/profile/",
                    test_lines=NO_AUTH_TESTS,
                ),
            ],
        ),
    ],
}

environment = {
    "id": "lab4-optimusprime-env",
    "name": "OptimusPrime lab4",
    "values": [
        {"key": "base_url", "value": BASE_URL, "enabled": True},
        {"key": "anon_base_url", "value": ANON_BASE_URL, "enabled": True},
        {"key": "username", "value": "api_admin", "enabled": True},
        {"key": "password", "value": "ApiAdmin123!", "enabled": True},
        {"key": "product_id", "value": "7", "enabled": True},
        {"key": "product_name", "value": "Сырник", "enabled": True},
        {"key": "csrf_token", "value": "", "enabled": True},
        {"key": "sessionid", "value": "", "enabled": True},
        {"key": "cart_item_id", "value": "", "enabled": True},
        {"key": "employee_id", "value": "", "enabled": True},
    ],
    "_postman_variable_scope": "environment",
}

(HERE / "collection.json").write_text(
    json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8"
)
(HERE / "environment.json").write_text(
    json.dumps(environment, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("written", HERE / "collection.json", HERE / "environment.json")
