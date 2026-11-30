"""Create deterministic accounts/data in the lab4 API database copy."""
import os
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lab4.settings_test")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.contrib.auth.models import User  # noqa: E402
from mainapp.models import Category, Client, Product  # noqa: E402

db_path = Path(settings.DATABASES["default"]["NAME"]).resolve()
expected = (PROJECT / "lab4" / "db" / "api_test.sqlite3").resolve()
if db_path != expected:
    raise SystemExit(f"Refusing to seed unexpected database: {db_path}")

admin, _ = User.objects.get_or_create(
    username="api_admin",
    defaults={"email": "api_admin@example.com", "is_staff": True, "is_superuser": True},
)
admin.email = "api_admin@example.com"
admin.is_staff = True
admin.is_superuser = True
admin.set_password("ApiAdmin123!")
admin.save()

Client.objects.update_or_create(
    user=admin,
    defaults={
        "fio": "API Тестовый Администратор",
        "birth_date": date(2000, 1, 1),
        "phone": "+375 (29) 123-45-67",
        "address": "г. Минск, ул. Тестовая, 1",
    },
)

regular, _ = User.objects.get_or_create(
    username="api_user",
    defaults={"email": "api_user@example.com"},
)
regular.email = "api_user@example.com"
regular.set_password("ApiUser123!")
regular.save()

category, _ = Category.objects.get_or_create(name="API Test")
product, _ = Product.objects.get_or_create(
    id=7,
    defaults={"category": category, "name": "Сырник", "price": "2000.00", "unit": "шт"},
)
product.category = product.category or category
product.save()

print(f"database={db_path}")
print(f"admin=api_admin password=ApiAdmin123! id={admin.id}")
print(f"user=api_user password=ApiUser123! id={regular.id}")
print(f"product_id={product.id} product_name={product.name}")
