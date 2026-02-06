from django.contrib import admin
from .models import Product, ContactQuery, UserRegistration, Cart, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    ordering = ['-created_at']

@admin.register(ContactQuery)
class ContactQueryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'mobile', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'email', 'query']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(UserRegistration)
class UserRegistrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'mobile', 'pincode', 'created_at']
    list_filter = ['created_at', 'pincode']
    search_fields = ['name', 'email', 'mobile', 'address']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user_email', 'product', 'quantity', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user_email', 'product__name']
    ordering = ['-added_at']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user_name', 'user_email', 'total_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'user_name', 'user_email']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    ordering = ['-created_at']
    inlines = [OrderItemInline]

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'price']
    search_fields = ['order__order_number', 'product__name']