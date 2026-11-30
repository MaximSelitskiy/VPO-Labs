from .base import BasePage


class LoginPage(BasePage):
    path = "/login/"

    def open(self):
        response = super().open()
        self.page.wait_for_selector("#id_username")
        return response

    @property
    def username_input(self):
        return self.page.locator("#id_username")

    @property
    def password_input(self):
        return self.page.locator("#id_password")

    @property
    def submit_button(self):
        return self.page.locator("form button[type='submit']").first

    def login(self, username, password):
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.submit_button.click()
        self.page.wait_for_load_state("load")
