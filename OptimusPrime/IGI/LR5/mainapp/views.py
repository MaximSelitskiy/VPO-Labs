import requests
import logging
import statistics
import calendar
import random
from datetime import date,timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Sum
from django.apps import apps
from django.utils import timezone
from django.core.exceptions import ObjectDoesNotExist
from .forms import ProductForm,OrderForm, CompanyInfoForm,ExtendedRegisterForm, StorePointForm,ArticleForm,EmployeeForm
from .models import Article, CompanyInfo, FAQ, Employee, Product, Order, OrderItem,Review,StorePoint,Client, StorePoint,Partner, Vacancy, Cart, CartItem, Product, PromoCode
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import io
import base64

logger = logging.getLogger(__name__)


def get_external_data():
    """Получение данных из внешних API (Курс НБ РБ и погода)"""
    exchange_rate = "Недоступно"
    weather_info = "Нет данных о погоде"
    
    try:
        response = requests.get('https://www.nbrb.by/api/exrates/rates/431', timeout=3)
        if response.status_code == 200:
            exchange_rate = response.json().get('Cur_OfficialRate')
    except Exception as e:
        logger.error(f"Ошибка API валют: {e}")

    try:
        weather_info = "Минск: +18°C, без осадков"
    except Exception as e:
        logger.error(f"Ошибка API погоды: {e}")

    return exchange_rate, weather_info


def home_view(request):
    """Главная страница: последняя новость"""
    last_article = Article.objects.order_by('-created_at').first()
    return render(request, 'mainapp/home.html', {'last_article': last_article})


def slider_view(request):
    """Страница-демонстрация слайдера (ЛР3, задание 1)."""
    slides = [
        {
            'image': 'mainapp/images/banner1.png',
            'caption': 'Скидка 20% на все свежие овощи',
            'url': reverse('products'),
        },
        {
            'image': 'mainapp/images/banner2.png',
            'caption': 'Бесплатная доставка от 50 руб.',
            'url': reverse('cart'),
        },
        {
            'image': 'mainapp/images/logo-desktop.png',
            'caption': 'Быстрая доставка продуктов на дом',
            'url': reverse('about'),
        },
    ]

    return render(request, 'mainapp/slider.html', {
        'slides': slides,
        'slider_delay': 5,
    })


def about_view(request):
    """О компании: берем первую запись из базы"""
    info = CompanyInfo.objects.first()
    return render(request, 'mainapp/about.html', {'info': info})

def news_view(request):
    """Список всех новостей"""
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'mainapp/news.html', {'articles': articles})

def faq_view(request):
    """Страница FAQ"""
    faqs = FAQ.objects.all()
    return render(request, 'mainapp/faq.html', {'faqs': faqs})

def employee_to_dict(employee):
    """Данные сотрудника для JSON-ответа при AJAX-добавлении."""
    return {
        'id': employee.id,
        'full_name': employee.display_name,
        'description': employee.description,
        'phone': employee.phone,
        'email': employee.email,
        'website': employee.website,
        'photo_url': employee.photo.url if employee.photo else '',
        'initials': employee.initials,
    }


def contacts_view(request):
    """Страница контактов: таблица сотрудников с добавлением через AJAX."""
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save()
            if is_ajax:
                return JsonResponse({'ok': True, 'employee': employee_to_dict(employee)})
            messages.success(request, f"Сотрудник «{employee.display_name}» добавлен.")
            return redirect('contacts')

        if is_ajax:
            errors = {
                field: [item['message'] for item in items]
                for field, items in form.errors.get_json_data().items()
            }
            return JsonResponse({'ok': False, 'errors': errors}, status=400)
    else:
        form = EmployeeForm()

    employees = list(Employee.objects.select_related('user').all())
    employees.sort(key=lambda employee: employee.display_name.lower())

    return render(request, 'mainapp/contacts.html', {
        'employees': employees,
        'form': form,
    })

@login_required
def profile_view(request):
    try:
        client_data = request.user.client
    except (ObjectDoesNotExist, AttributeError):
        client_data = None

    context = {
        'client': client_data  
    }
    return render(request, 'mainapp/profile.html', context)
        
    return render(request, 'mainapp/profile.html')

def reviews_view(request):
    """Страница отзывов с возможностью добавления нового"""
    if request.method == 'POST':
        if request.user.is_authenticated:
            text = request.POST.get('text', '').strip()
            rating = request.POST.get('rating', 5)
            
            if text:
                Review.objects.create(
                    user=request.user,
                    text=text,
                    rating=int(rating)
                )
                return redirect('profile')
        else:
            return redirect('login')

    reviews = Review.objects.all()
    return render(request, 'mainapp/reviews.html', {'reviews': reviews})

def generate_base64_chart(x_data, y_data, title, x_label, y_label, chart_type='bar'):
    plt.figure()
    if chart_type == 'bar':
        plt.bar(x_data, y_data)
    elif chart_type == 'plot':
        plt.plot(x_data, y_data, marker='o')  
        
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    
    plt.tight_layout()
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png)
    graphic = graphic.decode('utf-8')
    return f"data:image/png;base64,{graphic}"


def register_view(request):
    if request.method == 'POST':
        form = ExtendedRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            Client.objects.create(
                user=user,
                fio=form.cleaned_data.get('fio'),
                birth_date=form.cleaned_data.get('birth_date'),
                phone=form.cleaned_data.get('phone'),
                address=form.cleaned_data.get('address')
            )
            
            login(request, user)
            return redirect('home')
    else:
        form = ExtendedRegisterForm()
        
    return render(request, 'mainapp/register.html', {'form': form})


def products_view(request):
    """Витрина товаров для пользователей"""
    products = Product.objects.all().order_by('name')
    return render(request, 'mainapp/products.html', {'products': products})

def promocodes_view(request):
    """Страница доступных промокодов"""
    promocodes = PromoCode.objects.all().order_by('-is_active') # Активные сверху
    return render(request, 'mainapp/promocodes.html', {'promocodes': promocodes})


@user_passes_test(lambda u: u.is_superuser)
def statistics_view(request):
    """Статистика и графики аналитики (только для админа)"""
    rate, weather = get_external_data()    
    products_alphabetical = Product.objects.all().order_by('name')
    orders = Order.objects.all().order_by('id')
    orders_totals = []
    order_labels = []
    for idx, order in enumerate(orders, start=1):
        total = sum(item.quantity * item.product.price for item in order.orderitem_set.all())
        orders_totals.append(float(total))
        order_labels.append(f"Заказ №{order.id}") 
    
    total_sales = sum(orders_totals)
    avg_order = statistics.mean(orders_totals) if orders_totals else 0
    median_order = statistics.median(orders_totals) if orders_totals else 0

    popular_product = OrderItem.objects.values('product__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('-total_qty').first()

    product_sales = OrderItem.objects.values('product__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('product__name')
    
    chart_product_names = [item['product__name'] for item in product_sales]
    chart_product_qtys = [item['total_qty'] for item in product_sales]

    context = {
        'rate': rate,
        'weather': weather,
        'products': products_alphabetical,
        'total_sales': total_sales,
        'avg_order': avg_order,
        'median_order': median_order,
        'popular_product': popular_product,
        'chart_product_names': chart_product_names,
        'chart_product_qtys': chart_product_qtys,
        'chart_order_labels': order_labels,
        'chart_order_totals': orders_totals,
    }
    chart_products_encoded = generate_base64_chart(
    x_data=chart_product_names, 
    y_data=chart_product_qtys, 
    title="Популярность товаров", 
    x_label="Товары", 
    y_label="Продано (шт)",
    chart_type='bar'
    )

    chart_orders_encoded = generate_base64_chart(
    x_data=order_labels, 
    y_data=orders_totals, 
    title="Стоимость заказов", 
    x_label="ID Заказов", 
    y_label="Сумма (руб)",
    chart_type='plot'
    )

    context = {
        'rate': rate,
        'weather': weather,
        'products': products_alphabetical,
        'total_sales': total_sales,
        'avg_order': avg_order,
        'median_order': median_order,
        'popular_product': popular_product,
        'chart_products': chart_products_encoded,
        'chart_orders': chart_orders_encoded,
    }

    return render(request, 'mainapp/stats.html', context)

def create_order_view(request):
    """Заглушка для создания заказа"""
    if request.method == 'POST':
        logger.info(f"Пользователь {request.user} отправил данные для заказа")
        return redirect('home')
    return render(request, 'mainapp/order_form.html')

def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def onsite_admin_dashboard(request):
    """Вывод информации по виду товара и расчеты"""
    
    category_query = request.GET.get('category')
    if category_query:
        products = Product.objects.filter(category__name__icontains=category_query)
    else:
        products = Product.objects.all()

    order_id = request.GET.get('order_id')
    items_cost = 0
    delivery_cost = 5.00 
    total_sum = 0
    
    if order_id:
        order = get_object_or_404(Order, id=order_id)
        items_cost = sum(item.quantity * item.product.price for item in order.orderitem_set.all())
        total_sum = items_cost + delivery_cost

    return render(request, 'mainapp/onsite_admin.html', {
        'products': products,
        'items_cost': items_cost,
        'delivery_cost': delivery_cost,
        'total_sum': total_sum
    })

@user_passes_test(is_admin)
def edit_product(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('onsite_admin_dashboard')
    else:
        form = ProductForm(instance=product)
        
    return render(request, 'mainapp/form_template.html', {'form': form})

def superuser_required(user):
    return user.is_superuser

@user_passes_test(lambda u: u.is_superuser)
def admin_delete_view(request, model_name, pk):
    try:
        model = apps.get_model('mainapp', model_name)
    except LookupError:
        model = apps.get_model('auth', model_name) 
        
    obj = get_object_or_404(model, pk=pk)
    obj.delete()
    return redirect('admin_dashboard')

@user_passes_test(superuser_required)
def admin_dashboard(request):
    category_query = request.GET.get('category', '')
    regular_users = User.objects.filter(is_staff=False, is_superuser=False)
    companies = CompanyInfo.objects.all()
    orders = Order.objects.all()
    calculated_orders = []
    
    if category_query:
        products = Product.objects.filter(name__icontains=category_query)
    else:
        products = Product.objects.all()
    
    DELIVERY_PRICE = 5.00  
    for order in orders:
        items_cost = sum(item.quantity * item.product.price for item in order.orderitem_set.all())
        total_sum = float(items_cost) + DELIVERY_PRICE
        
        calculated_orders.append({
            'order': order,
            'items_cost': items_cost,
            'delivery_cost': DELIVERY_PRICE,
            'total_sum': total_sum
        })

    context = {
        'products': products,
        'orders_data': calculated_orders,
        'companies': companies,
        'category_query': category_query,
        'regular_users': regular_users, 
    }
    return render(request, 'mainapp/admin_dashboard.html', context)


@user_passes_test(superuser_required)
def manage_object(request, model_type, pk=None):
    if model_type == 'product':
        FormClass = ProductForm
        model_class = Product
    elif model_type == 'order':
        FormClass = OrderForm
        model_class = Order
    elif model_type == 'company':
        FormClass = CompanyInfoForm
        model_class = CompanyInfo
    else:
        from django.http import Http404
        raise Http404("Страница не найдена")

    obj = get_object_or_404(model_class, pk=pk) if pk else None

    if request.method == 'POST':
        if pk:
            form = FormClass(request.POST, request.FILES, instance=obj)
        else:
            form = FormClass(request.POST, request.FILES)
            
        if form.is_valid():
            if model_type == 'employee':
                birth_date = form.cleaned_data.get('birth_date')
                if birth_date:
                    from datetime import date
                    today = date.today()
                    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                    
                    if age < 18:
                        form.add_error('birth_date', f"Сотрудник должен быть совершеннолетним! Возраст: {age} лет.")
                        return render(request, 'mainapp/admin_form.html', {'form': form, 'model_type': model_type, 'pk': pk})
            
            form.save()
            return redirect('admin_dashboard')
            
    else:
        if pk:
            form = FormClass(instance=obj)
        else:
            form = FormClass()

    return render(request, 'mainapp/admin_form.html', {'form': form, 'model_type': model_type, 'pk': pk})
def is_employee(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_employee)
def employee_dashboard(request):
    """Панель управления для Сотрудника"""
    try:
        current_employee = request.user.employee 
        my_orders = Order.objects.filter(employee=current_employee)
    except (AttributeError, ObjectDoesNotExist):
        current_employee = None
        my_orders = Order.objects.all() if request.user.is_superuser else Order.objects.none()

    my_sales_total = sum(
        sum(item.total_price for item in order.orderitem_set.all()) 
        for order in my_orders
    )
    my_clients = list(set(order.client for order in my_orders if order.client))

    context = {
        'orders': my_orders,
        'sales_total': my_sales_total,
        'clients': my_clients,       
        'employee': current_employee,
    }
    return render(request, 'mainapp/employee_dashboard.html', context)

@user_passes_test(lambda u: u.is_superuser)
def make_user_employee(request, user_id):
    """Представление для превращения обычного пользователя в сотрудника администратором"""
    from django.contrib.auth.models import User
    
    target_user = get_object_or_404(User, id=user_id)
    
    target_user.is_staff = True
    target_user.save()
    
    employee, created = Employee.objects.get_or_create(
        user=target_user,
        defaults={'phone': '', 'description': 'Новый сотрудник службы доставки.'}
    )
    
    return redirect('admin_dashboard')

def global_context_processor(request):
    """Возвращает текущую дату, текстовый календарь и таймзону для base.html"""
    now = timezone.now() 
    user_tz = timezone.get_current_timezone_name() 
    local_now = timezone.localtime(now)
    cal = calendar.HTMLCalendar(calendar.MONDAY)
    html_calendar = cal.formatmonth(local_now.year, local_now.month)
    
    return {
        'current_date_formatted': local_now.strftime('%d/%m/%Y'),
        'current_date_iso': local_now.strftime('%Y-%m-%d'),
        'current_time_formatted': local_now.strftime('%H:%M:%S'),
        'user_timezone': user_tz,
        'text_calendar': html_calendar,
    }

def store_points(request):
    """Просмотр информации о точках продаж/выдачи"""
    points = StorePoint.objects.all()
    return render(request, 'mainapp/store_points.html', {'points': points})


@login_required
def buy_product(request, product_id):
    """Возможность зарегистрированного покупателя купить товар с гарантированным закреплением за сотрудником"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        try:
            client_profile = request.user.client
            if not client_profile.fio or not client_profile.phone:
                messages.error(request, "Перед покупкой необходимо заполнить ФИО и номер телефона в профиле!")
                return redirect('profile') 
        except (ObjectDoesNotExist, AttributeError):
            messages.error(request, "Пожалуйста, завершите регистрацию профиля клиента перед покупкой.")
            return redirect('profile')
        except (ObjectDoesNotExist, AttributeError):
            messages.error(request, "Для совершения покупок необходимо сначала заполнить профиль клиента.")
            return redirect('profile')

        active_employees = Employee.objects.filter(user__isnull=False)
        
        assigned_employee = None
        manager_name = "Служба поддержки"
        
        if active_employees.exists():
            assigned_employee = random.choice(active_employees)
            if assigned_employee.user.get_full_name().strip():
                manager_name = assigned_employee.user.get_full_name()
            else:
                manager_name = assigned_employee.user.username

        order = Order.objects.create(
            client=client_profile,
            delivery_date=date.today() + timedelta(days=1),
            employee=assigned_employee  
        )
        
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1
        )
        
        local_time = timezone.localtime(order.created_at).strftime('%H:%M:%S')
        messages.success(
        request, f"Заказ #{order.id} от {local_time} на '{product.name}' успешно оформлен! Ваш менеджер: {manager_name}."
        )
        return redirect('products')
        
    return redirect('products')

@login_required
def customer_history(request):
    try:
        client_profile = Client.objects.get(user=request.user)
    except Client.DoesNotExist:
        messages.error(request, "Профиль клиента не найден.")
        return redirect('products')
    user_orders = Order.objects.filter(client=client_profile).order_index_by_date = Order.objects.filter(client=client_profile).order_by('-created_at')
    DELIVERY_PRICE = 5.00  
    calculated_orders = []
    
    for order in user_orders:
        items_cost = sum(item.quantity * item.product.price for item in order.orderitem_set.all())
        total_sum = float(items_cost) + DELIVERY_PRICE
        
        calculated_orders.append({
            'order': order,
            'total_sum': total_sum
        })

    context = {
        'client_profile': client_profile,
        'orders_data': calculated_orders,
    }
    return render(request, 'mainapp/customer_history.html', context)

def staff_required(user):
    return user.is_authenticated and (user.is_superuser or user.is_staff)

def store_list(request):
    stores = StorePoint.objects.all()
    return render(request, 'mainapp/store_points.html', {'stores': stores})

@user_passes_test(staff_required)
def store_create(request):
    if request.method == 'POST':
        form = StorePointForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('store_points')
    else:
        form = StorePointForm()
    return render(request, 'mainapp/store_form.html', {'form': form, 'title': 'Добавить точку продаж'})

@user_passes_test(staff_required)
def store_update(request, pk):
    store = get_object_or_404(StorePoint, pk=pk)
    if request.method == 'POST':
        form = StorePointForm(request.POST, instance=store)
        if form.is_valid():
            form.save()
            return redirect('store_points')
    else:
        form = StorePointForm(instance=store)
    return render(request, 'mainapp/store_form.html', {'form': form, 'title': 'Редактировать точку'})

@user_passes_test(staff_required)
def store_delete(request, pk):
    store = get_object_or_404(StorePoint, pk=pk)
    if request.method == 'POST':
        store.delete()
        return redirect('store_points')
    return render(request, 'mainapp/store_confirm_delete.html', {'store': store})

@user_passes_test(staff_required)
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('news')  
    else:
        form = ArticleForm()
    return render(request, 'mainapp/admin_form.html', {'form': form, 'title': 'Добавить новость'})

@user_passes_test(staff_required)
def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            return redirect('news')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'mainapp/admin_form.html', {'form': form, 'title': 'Редактировать новость'})

@user_passes_test(staff_required)
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        article.delete()
        return redirect('news')
    return render(request, 'mainapp/store_confirm_delete.html', {'store': article})

def get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart

def home_view(request):
    last_article = Article.objects.order_by('-created_at').first()
    partners = Partner.objects.all()
    products = Product.objects.all()[:4] # Краткий каталог
    return render(request, 'mainapp/home.html', {
        'last_article': last_article,
        'partners': partners,
        'products': products
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'mainapp/product_detail.html', {'product': product})

def cart_view(request):
    cart = get_cart(request)
    items = CartItem.objects.filter(cart=cart)
    total = sum(item.total_price for item in items)
    return render(request, 'mainapp/cart.html', {'items': items, 'total': total})

def add_to_cart(request, product_id):
    cart = get_cart(request)
    product = get_object_or_404(Product, id=product_id)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('cart_view')

def update_cart(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(CartItem, id=item_id)
        action = request.POST.get('action')
        if action == 'increase':
            item.quantity += 1
        elif action == 'decrease' and item.quantity > 1:
            item.quantity -= 1
        item.save()
    return redirect('cart_view')

def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    return redirect('cart_view')

def checkout_view(request):
    return render(request, 'mainapp/checkout.html')

def privacy_view(request):
    return render(request, 'mainapp/privacy.html')

def vacancies_view(request):
    vacancies = Vacancy.objects.all()
    return render(request, 'mainapp/vacancies.html', {'vacancies': vacancies})

def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'mainapp/article_detail.html', {'article': article})

def certificate_view(request):
    company_info = CompanyInfo.objects.first()
    context = {
        "company_info": company_info,
    }
    return render(request, "mainapp/certificate.html", context)