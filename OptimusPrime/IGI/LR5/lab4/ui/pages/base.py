from urllib.parse import urljoin


class BasePage:
    """Small Page Object base with explicit waits and shared layout checks."""

    path = "/"

    def __init__(self, page, base_url):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path=None):
        target = path if path is not None else self.path
        response = self.page.goto(
            urljoin(self.base_url + "/", target.lstrip("/")),
            wait_until="domcontentloaded",
        )
        self.page.wait_for_load_state("load")
        return response

    def url(self, path=""):
        return urljoin(self.base_url + "/", path.lstrip("/"))

    def assert_no_horizontal_overflow(self, tolerance=2):
        metrics = self.page.evaluate(
            """() => ({
                scrollWidth: Math.max(
                    document.documentElement.scrollWidth,
                    document.body ? document.body.scrollWidth : 0
                ),
                innerWidth: window.innerWidth
            })"""
        )
        assert metrics["scrollWidth"] <= metrics["innerWidth"] + tolerance, (
            "Горизонтальное переполнение: "
            f"scrollWidth={metrics['scrollWidth']}, innerWidth={metrics['innerWidth']}"
        )
