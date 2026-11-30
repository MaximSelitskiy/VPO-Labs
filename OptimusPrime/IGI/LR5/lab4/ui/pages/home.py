from .base import BasePage


class HomePage(BasePage):
    path = "/"

    @property
    def header(self):
        return self.page.locator("header").first

    @property
    def navigation(self):
        return self.page.locator("header nav")

    def nav_link(self, name):
        return self.navigation.get_by_role("link", name=name, exact=True)

    @property
    def logo_candidate(self):
        # The current layout renders the logo as a plain <strong>, not a link.
        return self.page.locator("header p strong").first

    @property
    def favicon(self):
        return self.page.locator("link[rel='icon']")

    def stylesheet_hrefs(self):
        return self.page.locator("link[rel='stylesheet']").evaluate_all(
            "els => els.map(el => el.getAttribute('href'))"
        )
