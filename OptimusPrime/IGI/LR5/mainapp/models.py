from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from datetime import date
class CompanyInfo(models.Model):
    history = models.TextField(verbose_name="История по годам")
    requisites = models.TextField(verbose_name="Реквизиты")
    logo = models.ImageField(upload_to='company_logos/', null=True, blank=True, verbose_name="Логотип")
    video = models.FileField(upload_to='company_videos/', null=True, blank=True, verbose_name="Видео")
    certificate = models.TextField(verbose_name="Сертификат (текст)", blank=True)

class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    summary = models.CharField(max_length=255, verbose_name="Краткое содержание")
    content = models.TextField(verbose_name="Текст статьи")
    image = models.ImageField(upload_to='news_images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class FAQ(models.Model):
    question = models.CharField(max_length=255, verbose_name="Вопрос")
    answer = models.TextField(verbose_name="Ответ")
    added_at = models.DateField(auto_now_add=True, verbose_name="Дата добавления")

class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=255, blank=True, verbose_name="ФИО")
    photo = models.ImageField(upload_to='employees/', null=True, blank=True)
    description = models.TextField(verbose_name="Описание выполняемых работ")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    email = models.EmailField()
    website = models.URLField(blank=True, verbose_name="Сайт")
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")

    @property
    def display_name(self):
        if self.full_name:
            return self.full_name
        if self.user:
            return self.user.get_full_name() or self.user.username
        return f"Сотрудник #{self.pk}"

    @property
    def initials(self):
        parts = self.display_name.split()
        return ''.join(part[0] for part in parts[:2]).upper()

    def __str__(self):
        return self.display_name

class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount = models.CharField(max_length=50, verbose_name="Скидка (например, 25% или Бесплатная доставка)", default="10%")
    description = models.TextField(verbose_name="Описание", blank=True)
    is_active = models.BooleanField(default=True, verbose_name="Действующий")
    applicable_articles = models.ManyToManyField(Article, blank=True, verbose_name="Применимо к новостям/акциям")
    
def validate_age(born):
    today = date.today()
    age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    if age < 18:
        raise ValidationError("Возраст должен быть строго 18+")

class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    fio = models.CharField(max_length=255, verbose_name="ФИО")
    birth_date = models.DateField(validators=[validate_age], verbose_name="Дата рождения")
    phone_regex = RegexValidator(regex=r'^\+375 \(29\) \d{3}-\d{2}-\d{2}$', 
                                 message="Формат телефона: +375 (29) XXX-XX-XX")
    phone = models.CharField(validators=[phone_regex], max_length=20, verbose_name="Телефон")
    address = models.CharField(max_length=255, verbose_name="Адрес доставки")

    def __str__(self):
        return self.fio

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория")

    def __str__(self):
        return self.name

class Product(models.Model):
    UNIT_CHOICES = [('шт', 'Штуки'), ('кг', 'Килограммы'), ('л', 'Литры')]
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")
    name = models.CharField(max_length=200, verbose_name="Название товара")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    unit = models.CharField(max_length=5, choices=UNIT_CHOICES, verbose_name="Единица измерения")
    image = models.ImageField(upload_to='products/', null=True, blank=True, verbose_name="Изображение товара")
    def __str__(self):
        return self.name

class Order(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name="Клиент")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата продажи")
    delivery_date = models.DateField(verbose_name="Дата доставки")
    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Сотрудник/Менеджер")
    def __str__(self):
        return f"Заказ #{self.id} от {self.client.fio}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(verbose_name="Количество")

    @property
    def total_price(self):
        return self.quantity * self.product.price
    
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", null=True, blank=True)
    text = models.TextField(max_length=500, verbose_name="Текст отзыва")
    rating = models.IntegerField(default=5, verbose_name="Оценка (1-5)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата публикации")

class Meta:
    verbose_name = "Отзыв"
    verbose_name_plural = "Отзывы" 
    ordering = ['-created_at']

    def __str__(self):
        username = self.user.username if self.user else "Аноним"
        return f"Отзыв от {username} ({self.rating}★)"
    
class StorePoint(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название точки")
    address = models.CharField(max_length=255, verbose_name="Адрес")
    working_hours = models.CharField(max_length=100, verbose_name="Режим работы")

    def __str__(self):
        return self.name

class Partner(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название компании")
    logo = models.ImageField(upload_to='partners/', verbose_name="Логотип")
    website = models.URLField(verbose_name="Ссылка на сайт")

    def __str__(self):
        return self.name

class Vacancy(models.Model):
    title = models.CharField(max_length=200, verbose_name="Должность")
    description = models.TextField(verbose_name="Описание")
    salary = models.CharField(max_length=100, verbose_name="Зарплата")
    added_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.title

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def total_price(self):
        return self.quantity * self.product.price