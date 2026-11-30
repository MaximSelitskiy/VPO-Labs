"""Settings for the lab4 API test server.

The production project keeps its SQLite database in ``db.sqlite3``.  For
Postman/Newman and security checks we use a separate copy so the working
database is never modified.
"""
from core.settings import *  # noqa: F401,F403

DATABASES = {
    "default": {
        **DATABASES["default"],  # noqa: F405
        "NAME": BASE_DIR / "lab4" / "db" / "api_test.sqlite3",  # noqa: F405
    }
}
