import os
import re
from datetime import date
from pathlib import Path

os.environ.setdefault("PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS", "1")
# Playwright's sync API creates an event loop; Django's async-safety guard would
# otherwise reject ORM calls from setUp/tearDown.  SQLite is still used from the
# same thread by this test process.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

from django.contrib.auth.models import User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from playwright.sync_api import sync_playwright

from mainapp.models import Article, Category, Client, CompanyInfo, Employee, FAQ, Product

LAB4_DIR = Path(__file__).resolve().parents[2] / "lab4"
SCREENSHOT_ROOT = LAB4_DIR / "screenshots"
BROWSER = os.environ.get("BROWSER", "chromium").lower()
HEADLESS = os.environ.get("HEADLESS", "1") != "0"


class PlaywrightTestCase(StaticLiveServerTestCase):
    """Django test database + a real HTTP server + one Playwright browser."""

    browser_name = BROWSER

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._playwright = sync_playwright().start()
        browser_type = getattr(cls._playwright, cls.browser_name)
        cls.browser = browser_type.launch(headless=HEADLESS)
        cls.context = cls.browser.new_context(
            viewport={"width": 1440, "height": 900},
            locale="ru-RU",
        )

    @classmethod
    def tearDownClass(cls):
        try:
            cls.context.close()
            cls.browser.close()
            cls._playwright.stop()
        finally:
            super().tearDownClass()

    def setUp(self):
        super().setUp()
        self._failed = False
        self.page = self.context.new_page()
        self.console_errors = []
        self.page_errors = []
        self.responses = []
        self.page.on(
            "console",
            lambda message: self.console_errors.append(
                f"{message.text} @ {(message.location or {}).get('url', '')}"
            )
            if message.type == "error"
            else None,
        )
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))
        self.page.on(
            "response",
            lambda response: self.responses.append((response.status, response.url)),
        )
        self.create_base_data()

    def _callTestMethod(self, method):
        try:
            super()._callTestMethod(method)
        except Exception:
            self._failed = True
            raise

    def tearDown(self):
        if self._failed:
            safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", self.id())
            target = SCREENSHOT_ROOT / self.browser_name / f"{safe_name}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                self.page.screenshot(path=str(target), full_page=True)
            except Exception:
                pass
        self.page.close()

    def create_base_data(self):
        self.user = User.objects.create_user(
            username="ui_user",
            password="UiTest123!",
            email="ui_user@example.com",
        )
        self.client_profile = Client.objects.create(
            user=self.user,
            fio="UI Тестовый Пользователь",
            birth_date=date(2000, 1, 1),
            phone="+375 (29) 123-45-67",
            address="г. Минск, ул. Тестовая, 1",
        )
        self.category = Category.objects.create(name="Тестовая категория")
        self.product = Product.objects.create(
            category=self.category,
            name="Тестовый хлеб",
            price="2.50",
            unit="шт",
        )
        self.article = Article.objects.create(
            title="Тестовая новость",
            summary="Короткое описание тестовой новости.",
            content="Текст тестовой новости для проверки отображения.",
        )
        CompanyInfo.objects.create(
            history="История тестовой компании.",
            requisites="УНП 123456789",
            certificate="Сертификат качества.",
        )
        FAQ.objects.create(question="Тестовый вопрос?", answer="Тестовый ответ.")
        Employee.objects.create(
            full_name="Тестовый Сотрудник",
            description="Тестовая должность",
            phone="+375 (29) 111-22-33",
            email="employee@example.com",
            website="https://example.com/employee.html",
        )

    def same_origin_bad_responses(self):
        return [
            (status, url)
            for status, url in self.responses
            if url.startswith(self.live_server_url) and status >= 400
        ]
