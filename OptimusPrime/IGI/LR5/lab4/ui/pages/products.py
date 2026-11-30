from .base import BasePage


class ProductsPage(BasePage):
    path = "/products/"

    @property
    def rows(self):
        return self.page.locator("main table tbody tr")

    def row_with_text(self, text):
        return self.rows.filter(has_text=text)

    def add_to_cart(self, product_name):
        row = self.row_with_text(product_name)
        row.locator("button[type='submit']").click()
        self.page.wait_for_load_state("load")
