"""Security checks for OptimusPrime IGI/LR5 (lab4).

The script talks to the already running test server (lab4.settings_test, port
8001) and uses the isolated database copy for setup/verification.  It never
touches the working db.sqlite3.

Usage:
    /path/to/venv/bin/python lab4/security/check_security.py
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

LAB4 = Path(__file__).resolve().parents[1]
PROJECT = LAB4.parent
sys.path.insert(0, str(PROJECT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lab4.settings_test")

import django  # noqa: E402

django.setup()

import requests  # noqa: E402
from django.contrib.auth.models import User  # noqa: E402
from django.conf import settings  # noqa: E402

from mainapp.models import Cart, CartItem, Employee, Product  # noqa: E402

BASE = "http://127.0.0.1:8001"
FIXTURES = LAB4 / "postman" / "fixtures" / "test-photo.png"
REPORTS = LAB4 / "reports"
RESULTS = []
EVIDENCE = {}


def record(section, name, status, detail):
    RESULTS.append({"section": section, "name": name, "status": status, "detail": detail})
    print(f"[{status}] {section}: {name} — {detail}")


def login(username, password):
    session = requests.Session()
    session.get(f"{BASE}/login/", timeout=15)
    token = session.cookies.get("csrftoken", "")
    response = session.post(
        f"{BASE}/login/",
        data={
            "username": username,
            "password": password,
            "csrfmiddlewaretoken": token,
        },
        headers={"Referer": f"{BASE}/login/"},
        allow_redirects=False,
        timeout=15,
    )
    return session, response


def cleanup():
    User.objects.filter(username__in=["sec_attacker", "sec_victim", "sec_promote"]).delete()
    Employee.objects.filter(full_name__in=["Security Test Employee", "Security Anonymous Employee"]).delete()
    Product.objects.filter(name__startswith="SEC ").delete()


def setup_data():
    cleanup()
    attacker = User.objects.create_user("sec_attacker", password="SecAttacker123!")
    victim = User.objects.create_user("sec_victim", password="SecVictim123!")
    product = Product.objects.get(id=7)
    victim_cart = Cart.objects.create(user=victim)
    item = CartItem.objects.create(cart=victim_cart, product=product, quantity=1)
    return attacker, victim, product, victim_cart, item


def check_anonymous_access():
    paths = ["/profile/", "/panel/", "/stats/", "/employee-panel/", "/control-panel/"]
    for path in paths:
        response = requests.get(BASE + path, allow_redirects=False, timeout=15)
        ok = response.status_code == 302 and "/login/" in response.headers.get("Location", "")
        record(
            "Доступ без авторизации",
            path,
            "PASS" if ok else "FAIL",
            f"HTTP {response.status_code}, Location={response.headers.get('Location', '—')}",
        )


def check_non_superuser(attacker):
    session, login_response = login("sec_attacker", "SecAttacker123!")
    if login_response.status_code != 302:
        record("Авторизация", "вход sec_attacker", "FAIL", f"HTTP {login_response.status_code}")
        return
    record("Авторизация", "вход sec_attacker", "PASS", "HTTP 302 → /profile/")
    for path in ["/panel/", "/stats/", "/control-panel/", "/admin/"]:
        response = session.get(BASE + path, allow_redirects=False, timeout=15)
        closed = response.status_code in (302, 403)
        record(
            "Доступ обычного пользователя к админ-разделам",
            path,
            "PASS" if closed else "FAIL",
            f"HTTP {response.status_code}, Location={response.headers.get('Location', '—')}",
        )
        if path == "/panel/" and response.status_code == 302:
            record(
                "Доступ обычного пользователя к админ-разделам",
                "поведение 302 вместо 403",
                "INFO",
                "аутентифицированный пользователь перенаправляется на /login/, а не получает 403",
            )


def check_idor(victim, victim_cart, product):
    anon = requests.Session()
    victim_item = CartItem.objects.create(cart=victim_cart, product=product, quantity=1)
    response = anon.get(f"{BASE}/cart/remove/{victim_item.id}/", allow_redirects=False, timeout=15)
    still_exists = CartItem.objects.filter(id=victim_item.id).exists()
    record(
        "IDOR корзины",
        "анонимное GET-удаление чужой позиции",
        "FAIL" if not still_exists else "PASS",
        f"HTTP {response.status_code}; позиция id={victim_item.id} "
        f"{'удалена' if not still_exists else 'осталась'}",
    )

    attacker_session, _ = login("sec_attacker", "SecAttacker123!")
    victim_item = CartItem.objects.create(cart=victim_cart, product=product, quantity=1)
    token = attacker_session.cookies.get("csrftoken", "")
    response = attacker_session.post(
        f"{BASE}/cart/update/{victim_item.id}/",
        data={"action": "increase", "csrfmiddlewaretoken": token},
        headers={"Referer": f"{BASE}/cart/", "X-CSRFToken": token},
        allow_redirects=False,
        timeout=15,
    )
    victim_item.refresh_from_db()
    record(
        "IDOR корзины",
        "чужой пользователь меняет количество",
        "FAIL" if victim_item.quantity != 1 else "PASS",
        f"HTTP {response.status_code}; quantity={victim_item.quantity} "
        f"(ожидалось 1 у владельца)",
    )


def check_state_changing_get(product):
    anon = requests.Session()
    before_items = CartItem.objects.count()
    before_carts = set(Cart.objects.values_list("id", flat=True))
    response = anon.get(f"{BASE}/cart/add/{product.id}/", allow_redirects=False, timeout=15)
    after_items = CartItem.objects.count()
    new_carts = Cart.objects.exclude(id__in=before_carts)
    new_cart_items = CartItem.objects.filter(cart__in=new_carts).count()
    record(
        "Изменение состояния через GET (CSRF)",
        f"GET /cart/add/{product.id}/ без CSRF-токена",
        "FAIL" if after_items > before_items else "PASS",
        f"HTTP {response.status_code}; позиций в БД: {before_items} → {after_items} "
        f"(в новой анонимной корзине: {new_cart_items})",
    )

    admin_session, _ = login("api_admin", "ApiAdmin123!")
    temp = Product.objects.create(
        category=product.category, name="SEC Delete Me", price="1.00", unit="шт"
    )
    response = admin_session.get(
        f"{BASE}/admin-panel/delete/product/{temp.id}/",
        allow_redirects=False,
        timeout=15,
    )
    record(
        "Изменение состояния через GET (CSRF)",
        "GET /admin-panel/delete/.../ (товар SEC Delete Me)",
        "FAIL" if not Product.objects.filter(id=temp.id).exists() else "PASS",
        f"HTTP {response.status_code}; товар "
        f"{'удалён' if not Product.objects.filter(id=temp.id).exists() else 'остался'}",
    )


def check_debug_leak():
    response = requests.get(f"{BASE}/checkout/", timeout=30)
    body = response.text
    (REPORTS / "security-debug-500.html").write_text(body, encoding="utf-8")
    markers = {
        "HTTP 500": response.status_code == 500,
        "Traceback": "Traceback" in body or "NoReverseMatch" in body,
        "абсолютный путь": str(PROJECT) in body or "/home/maxich-prime" in body,
        "фрагмент SECRET_KEY": "django-insecure-kz" in body,
        "DEBUG=True": "DEBUG = True" in body,
    }
    record(
        "Утечка отладочной информации",
        "GET /checkout/ при DEBUG=True",
        "FAIL" if markers["HTTP 500"] and markers["Traceback"] else "PASS",
        ", ".join(f"{key}={value}" for key, value in markers.items()),
    )
    EVIDENCE["debug_markers"] = markers


def check_headers_and_cookies():
    session, login_response = login("api_user", "ApiUser123!")
    response = session.get(f"{BASE}/", timeout=15)
    wanted = [
        "Content-Security-Policy",
        "Strict-Transport-Security",
        "X-Content-Type-Options",
        "X-Frame-Options",
        "Referrer-Policy",
        "Permissions-Policy",
    ]
    headers = {name: response.headers.get(name, "—") for name in wanted}
    missing = [name for name, value in headers.items() if value == "—"]
    record(
        "Заголовки безопасности",
        "GET /",
        "INFO",
        "; ".join(f"{name}={value}" for name, value in headers.items()),
    )
    record(
        "Заголовки безопасности",
        "отсутствующие заголовки",
        "FAIL" if missing else "PASS",
        ", ".join(missing) or "все проверяемые заголовки присутствуют",
    )

    set_cookies = login_response.raw.headers.getlist("Set-Cookie")
    session_cookie = next(
        (value for value in set_cookies if value.startswith("sessionid=")), ""
    )
    csrf_cookie = next(
        (value for value in set_cookies if value.startswith("csrftoken=")), ""
    )
    record(
        "Cookie",
        "флаги sessionid при входе",
        "FAIL"
        if session_cookie
        and ("Secure" not in session_cookie or "HttpOnly" not in session_cookie)
        else "PASS",
        session_cookie or "Set-Cookie не пришёл",
    )
    record(
        "Cookie",
        "флаги csrftoken при входе",
        "INFO",
        csrf_cookie or "Set-Cookie не пришёл (токен уже был в сессии)",
    )
    EVIDENCE["headers"] = headers
    EVIDENCE["login_set_cookie"] = set_cookies


def check_public_contacts_post():
    if not FIXTURES.exists():
        record("Публичный JSON-эндпоинт", "POST /contacts/", "INFO", "нет файла фикстуры")
        return
    session = requests.Session()
    session.get(f"{BASE}/contacts/", timeout=15)
    token = session.cookies.get("csrftoken", "")
    before = Employee.objects.count()
    with FIXTURES.open("rb") as photo:
        response = session.post(
            f"{BASE}/contacts/",
            data={
                "full_name": "Security Anonymous Employee",
                "description": "Создан без авторизации",
                "phone": "+375 (29) 000-00-00",
                "email": "security@example.com",
                "website": "https://example.com/security.html",
                "csrfmiddlewaretoken": token,
            },
            files={"photo": ("photo.png", photo, "image/png")},
            headers={
                "X-Requested-With": "XMLHttpRequest",
                "Referer": f"{BASE}/contacts/",
                "X-CSRFToken": token,
            },
            timeout=20,
        )
    created = Employee.objects.filter(full_name="Security Anonymous Employee").exists()
    record(
        "Публичный JSON-эндпоинт",
        "POST /contacts/ без авторизации создаёт сотрудника",
        "FAIL" if created else "PASS",
        f"HTTP {response.status_code}; сотрудников было {before}, создан={created}",
    )


def logging_audit():
    logging_config = settings.LOGGING
    handlers = logging_config.get("handlers", {})
    file_handlers = [
        name for name, config in handlers.items() if "File" in config.get("class", "")
    ]
    record(
        "Логирование",
        "конфигурация LOGGING",
        "INFO",
        f"handlers={list(handlers)}, файловых handlers={len(file_handlers)}; "
        "delivery_debug.log в settings.py не упоминается",
    )
    record(
        "Логирование",
        "события безопасности",
        "FAIL" if not file_handlers else "PASS",
        "только console-вывод; нет логирования входов, смены пароля, "
        "удаления объектов и ошибок доступа",
    )


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    existing_carts = set(Cart.objects.values_list("id", flat=True))
    attacker, victim, product, victim_cart, victim_item = setup_data()
    try:
        check_anonymous_access()
        check_non_superuser(attacker)
        check_idor(victim, victim_cart, product)
        check_state_changing_get(product)
        check_debug_leak()
        check_headers_and_cookies()
        check_public_contacts_post()
        logging_audit()
    finally:
        cleanup()
        Cart.objects.exclude(id__in=existing_carts).delete()

    payload = {
        "base_url": BASE,
        "database": str(settings.DATABASES["default"]["NAME"]),
        "generated_at": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
        "results": RESULTS,
        "evidence": EVIDENCE,
    }
    (REPORTS / "security-results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"written {REPORTS / 'security-results.json'}")


if __name__ == "__main__":
    main()
