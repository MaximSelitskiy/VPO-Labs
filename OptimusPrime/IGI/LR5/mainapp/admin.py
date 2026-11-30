from django.contrib import admin
from .models import CompanyInfo, Article, FAQ, Employee, Review, PromoCode
from .models import Client, Category, Product, Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1 

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'created_at', 'delivery_date')
    list_filter = ('created_at', 'delivery_date')
    inlines = [OrderItemInline] 

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'unit')
    list_filter = ('category', 'unit')
    search_fields = ('name',)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'phone', 'email', 'website')
    search_fields = ('full_name', 'phone', 'email')
    list_filter = ('website',)

admin.site.register(Client)
admin.site.register(Category)
admin.site.register(CompanyInfo)
admin.site.register(Article)
admin.site.register(FAQ)
admin.site.register(Review)
admin.site.register(PromoCode)
