from .base import BasePage


class CartPage(BasePage):
    path = "/cart/"

    @property
    def checkout_link(self):
        return self.page.get_by_role("link", name="Оформить заказ", exact=False)
