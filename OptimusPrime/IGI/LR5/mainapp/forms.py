from django import forms
from .models import Product, Order, CompanyInfo,StorePoint, Employee
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Client,Article
from datetime import date
import re

PHONE_RE = re.compile(r'^(\+375|8)\s*\(?\d{2,3}\)?[\s-]*\d{3}[\s-]?\d{2}[\s-]?\d{2}$')
WEBSITE_RE = re.compile(r'^https?://[^\s/]+/[^\s]*\.(php|html)(?:[?#][^\s]*)?$', re.IGNORECASE)
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;'}),
            'price': forms.NumberInput(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;'}),
            'unit': forms.TextInput(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;'}),
        }

class CompanyInfoForm(forms.ModelForm):
    class Meta:
        model = CompanyInfo
        fields = '__all__'

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = '__all__'

class ExtendedRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта (Email)") 
    fio = forms.CharField(max_length=255, required=True, label="Ваше ФИО")
    birth_date = forms.DateField(
        required=True, 
        label="Дата рождения", 
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    phone = forms.CharField(
        max_length=20, \
        required=True, 
        label="Телефон (+375 (29) XXX-XX-XX)",
        initial="+375 (29) "
    )
    address = forms.CharField(max_length=255, required=True, label="Адрес доставки")

    def clean_birth_date(self):
        birth_date = self.cleaned_data.get('birth_date')
        if birth_date:
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            if age < 18:
                raise forms.ValidationError(f"Регистрация отклонена. Вам {age} лет. Наш сервис строго 18+!")
        return birth_date

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
    
class StorePointForm(forms.ModelForm):
    class Meta:
        model = StorePoint
        fields = ['name', 'address', 'working_hours']
        widgets = {
            'name': forms.TextInput(attrs={'style': 'width: 100%; padding: 5px;'}),
            'address': forms.TextInput(attrs={'style': 'width: 100%; padding: 5px;'}),
            'working_hours': forms.TextInput(attrs={'style': 'width: 100%; padding: 5px;', 'placeholder': 'Пн-Пт: 9:00-18:00'}),
        }

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = '__all__'  
        widgets = {
            'title': forms.TextInput(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;'}),
            'summary': forms.TextInput(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;'}),
            'content': forms.Textarea(attrs={'style': 'width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #cbd5e1;', 'rows': 5}),
        }


class EmployeeForm(forms.ModelForm):
    website = forms.CharField(
        required=True,
        max_length=200,
        label="Сайт (URL) *",
        widget=forms.URLInput(attrs={
            'placeholder': 'https://example.com/about.html',
            'class': 'employee-form__input',
        }),
        help_text="Начинается с http:// или https:// и заканчивается на .php или .html",
    )

    class Meta:
        model = Employee
        fields = ['full_name', 'photo', 'description', 'phone', 'email', 'website']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Иванов Иван Иванович',
                'class': 'employee-form__input',
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Описание выполняемых работ',
                'rows': 3,
                'class': 'employee-form__input',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+375 (29) 111-22-33',
                'class': 'employee-form__input',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'employee@fooddelivery.by',
                'class': 'employee-form__input',
            }),
            'photo': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'class': 'employee-form__file',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['full_name'].required = True
        self.fields['photo'].required = True
        self.fields['description'].required = True
        self.fields['phone'].required = True
        self.fields['email'].required = True

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError(
                "Неверный формат телефона. Примеры: 80291112233, "
                "8 (029) 1112233, +375 (29) 111-22-33, +375 (29) 111 22 33."
            )
        return phone

    def clean_website(self):
        website = (self.cleaned_data.get('website') or '').strip()
        if website and not WEBSITE_RE.match(website):
            raise forms.ValidationError(
                "URL должен начинаться с http:// или https:// и заканчиваться на .php или .html."
            )
        return website
