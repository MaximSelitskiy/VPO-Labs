from .base import BasePage


class ContactsPage(BasePage):
    path = "/contacts/"

    def open(self):
        response = super().open()
        self.page.wait_for_selector("#employees-pagination .pagination-button")
        return response

    @property
    def visible_rows(self):
        return self.page.locator("tr.employee-row:visible")

    @property
    def status(self):
        return self.page.locator("#employees-status")

    @property
    def search_input(self):
        return self.page.locator("#employee-search")

    @property
    def search_button(self):
        return self.page.locator("#employee-search-button")

    @property
    def reset_button(self):
        return self.page.locator("#employee-reset-button")

    def page_button(self, number):
        return self.page.get_by_role("button", name=f"Страница {number}", exact=True)

    def search(self, text):
        self.search_input.fill(text)
        self.search_button.click()
