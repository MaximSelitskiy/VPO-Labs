import re

from playwright.sync_api import expect

from mainapp.models import Article, Employee, Product

from .base_test import SCREENSHOT_ROOT, PlaywrightTestCase
from .pages.cart import CartPage
from .pages.contacts import ContactsPage
from .pages.home import HomePage
from .pages.login import LoginPage
from .pages.products import ProductsPage


class UiTests(PlaywrightTestCase):
    def setUp(self):
        super().setUp()
        self.home = HomePage(self.page, self.live_server_url)
        self.login_page = LoginPage(self.page, self.live_server_url)
        self.products_page = ProductsPage(self.page, self.live_server_url)
        self.cart_page = CartPage(self.page, self.live_server_url)
        self.contacts_page = ContactsPage(self.page, self.live_server_url)

    def login(self):
        self.login_page.open()
        self.login_page.login("ui_user", "UiTest123!")
        self.page.wait_for_url(re.compile(r"/profile/$"))

    def test_01_home_navigation_and_hover(self):
        response = self.home.open()
        self.assertEqual(response.status, 200)
        expect(self.page).to_have_title(re.compile("Доставка продуктов"))
        expect(self.home.header).to_be_visible()
        expect(self.home.navigation).to_be_visible()

        products_link = self.home.nav_link("Товары")
        color_before = products_link.evaluate("el => getComputedStyle(el).color")
        products_link.hover()
        expect(products_link).not_to_have_css("color", color_before)

        products_link.click()
        self.page.wait_for_url(re.compile(r"/products/$"))
        expect(self.page.get_by_role("heading", name="Каталог продуктов")).to_be_visible()

        self.home.nav_link("Главная").click()
        self.page.wait_for_url(
            re.compile(r"^" + re.escape(self.live_server_url) + r"/$")
        )
        expect(self.home.header).to_be_visible()

    def test_02_favicon_and_css_available(self):
        self.home.open()
        favicon_href = self.home.favicon.get_attribute("href")
        self.assertTrue(favicon_href, "У favicon отсутствует href")
        favicon_response = self.page.request.get(self.home.url(favicon_href))
        self.assertEqual(favicon_response.status, 200)
        self.assertIn("image", favicon_response.headers.get("content-type", ""))

        css_hrefs = [href for href in self.home.stylesheet_hrefs() if href]
        self.assertTrue(css_hrefs, "Подключённые stylesheet не найдены")
        style_response = self.page.request.get(self.home.url(css_hrefs[0]))
        self.assertEqual(style_response.status, 200)
        self.assertIn("text/css", style_response.headers.get("content-type", ""))

    def test_03_logo_leads_to_home(self):
        self.home.open()
        logo = self.home.logo_candidate
        expect(logo).to_be_visible()
        self.assertTrue(
            logo.evaluate("el => !!el.closest('a')"),
            "Логотип в шапке не обёрнут в ссылку на главную",
        )

    def test_04_login_focus_and_profile(self):
        self.login_page.open()
        self.login_page.username_input.click()
        active_id = self.page.evaluate("() => document.activeElement && document.activeElement.id")
        self.assertEqual(active_id, "id_username")

        self.login_page.login("ui_user", "UiTest123!")
        self.page.wait_for_url(re.compile(r"/profile/$"))
        expect(self.page.get_by_role("heading", name="Личный кабинет")).to_be_visible()
        expect(self.page.locator("body")).to_contain_text("ui_user")

    def test_05_invalid_login_shows_error(self):
        self.login_page.open()
        self.login_page.login("ui_user", "wrong-password")
        expect(self.page.locator("body")).to_contain_text(
            "Ошибка: Неверное имя пользователя или пароль."
        )
        self.assertTrue(self.page.url.endswith("/login/"))

    def test_06_mobile_viewport_has_no_horizontal_overflow(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        try:
            self.home.open()
            self.home.assert_no_horizontal_overflow()

            self.products_page.open()
            self.products_page.assert_no_horizontal_overflow()
            expect(self.page.get_by_role("heading", name="Каталог продуктов")).to_be_visible()
        finally:
            self.page.set_viewport_size({"width": 1440, "height": 900})

    def test_07_many_products_and_long_name(self):
        long_name = ("Очень длинное название товара для проверки переноса текста " * 3).strip()
        for index in range(24):
            Product.objects.create(
                category=self.category,
                name=f"Товар {index:02d}",
                price="10.00",
                unit="шт",
            )
        Product.objects.create(
            category=self.category,
            name=long_name[:200],
            price="99.99",
            unit="кг",
        )

        self.products_page.open()
        expect(self.products_page.rows).to_have_count(26)
        expect(self.page.locator("main table")).to_contain_text(long_name[:60])
        self.products_page.assert_no_horizontal_overflow()

    def test_08_empty_catalog_and_news_states(self):
        Product.objects.all().delete()
        Article.objects.all().delete()

        products_response = self.products_page.open()
        self.assertEqual(products_response.status, 200)
        expect(self.page.locator("main table")).to_contain_text(
            "Каталог товаров временно пуст."
        )

        news_response = self.page.goto(
            self.home.url("/news/"), wait_until="domcontentloaded"
        )
        self.assertEqual(news_response.status, 200)
        expect(self.page.locator("main")).to_contain_text("Новостей пока нет.")

    def test_09_contacts_pagination_search_and_sort(self):
        for index in range(1, 12):
            Employee.objects.create(
                full_name=f"Сотрудник {index:02d}",
                description=f"Должность {index}",
                phone=f"+375 (29) 111-22-{index:02d}",
                email=f"employee{index}@example.com",
                website=f"https://example.com/employee{index}.html",
            )

        self.contacts_page.open()
        expect(self.contacts_page.visible_rows).to_have_count(3)
        expect(self.contacts_page.status).to_contain_text("Показано 1–3 из 12")

        self.contacts_page.page_button(2).click()
        expect(self.contacts_page.status).to_contain_text("Страница 2")
        expect(self.contacts_page.visible_rows).to_have_count(3)

        self.contacts_page.search("Сотрудник 11")
        expect(self.contacts_page.visible_rows).to_have_count(1)
        expect(self.contacts_page.status).to_contain_text("Показано 1–1 из 1")

        self.contacts_page.reset_button.click()
        expect(self.contacts_page.visible_rows).to_have_count(3)

        self.page.locator("button[data-sort-key='full_name']").click()
        expect(self.contacts_page.visible_rows.first).to_contain_text("Сотрудник 01")

    def test_10_key_pages_have_no_console_or_same_origin_errors(self):
        paths = ["/", "/products/", "/news/", "/faq/", "/contacts/", "/cart/", "/login/", "/about/"]
        for path in paths:
            response = self.page.goto(self.home.url(path), wait_until="domcontentloaded")
            self.page.wait_for_load_state("load")
            self.assertIsNotNone(response)
            self.assertLess(response.status, 400, f"{path} вернул {response.status}")

        self.assertEqual(self.page_errors, [])
        external_markers = (
            "fonts.googleapis.com",
            "fonts.gstatic.com",
            "yandex.ru",
            "yandex.net",
        )
        relevant = [
            message
            for message in self.console_errors
            if not any(marker in message for marker in external_markers)
        ]
        self.assertEqual(relevant, [])
        self.assertEqual(
            self.same_origin_bad_responses(),
            [],
            "Найдены 4xx/5xx ответы для ресурсов того же origin",
        )

    def test_11_add_to_cart_leads_to_cart(self):
        self.login()
        self.products_page.open()
        with self.page.expect_navigation(wait_until="load") as navigation:
            self.products_page.row_with_text("Тестовый хлеб").locator(
                "button[type='submit']"
            ).click()
        response = navigation.value
        self.assertEqual(response.status, 302)
        self.assertTrue(self.page.url.endswith("/cart/"))

    def test_12_checkout_page_opens(self):
        self.login()
        response = self.page.goto(
            self.home.url("/checkout/"), wait_until="domcontentloaded"
        )
        self.assertEqual(response.status, 200)

    def test_13_logout_button_is_available(self):
        self.login()
        logout_input = self.page.locator(
            "form[action='/logout/'] input[type='submit']"
        )
        expect(logout_input).to_be_visible()
        self.assertFalse(
            logout_input.is_disabled(),
            "Кнопка выхода disabled, пользователь не может разлогиниться через UI",
        )
        self.assertNotEqual(
            logout_input.get_attribute("formaction"),
            "/draft",
            "У кнопки выхода задан посторонний formaction=/draft",
        )

    def test_14_long_and_short_news_text(self):
        short_title = "Короткая новость"
        long_title = ("Очень длинный заголовок новости для проверки переноса текста " * 3)[:200]
        Article.objects.create(
            title=short_title,
            summary="Короткое описание.",
            content="Короткий текст.",
        )
        Article.objects.create(
            title=long_title,
            summary="Длинное описание " * 10,
            content="Длинный текст новости. " * 100,
        )
        response = self.page.goto(
            self.home.url("/news/"), wait_until="domcontentloaded"
        )
        self.assertEqual(response.status, 200)
        expect(self.page.locator("main")).to_contain_text(short_title)
        expect(self.page.locator("main")).to_contain_text(long_title[:60])
        self.home.assert_no_horizontal_overflow()

    def test_15_mobile_emulation_uses_viewport_meta(self):
        device = self._playwright.devices["iPhone 13"]
        context = self.browser.new_context(**device)
        page = context.new_page()
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", self.id())
        screenshot = SCREENSHOT_ROOT / self.browser_name / f"{safe_name}.mobile.png"
        screenshot.parent.mkdir(parents=True, exist_ok=True)
        try:
            page.goto(self.home.url("/"), wait_until="domcontentloaded")
            page.screenshot(path=str(screenshot), full_page=True)
            viewport_meta = page.locator("meta[name='viewport']")
            self.assertGreater(
                viewport_meta.count(),
                0,
                "В <head> отсутствует meta name='viewport': мобильный браузер "
                "открывает страницу в режиме увеличенного рабочего стола",
            )
            inner_width = page.evaluate("() => window.innerWidth")
            self.assertLessEqual(
                abs(inner_width - device["viewport"]["width"]),
                1,
                f"window.innerWidth={inner_width}, ожидался {device['viewport']['width']}",
            )
        finally:
            context.close()
