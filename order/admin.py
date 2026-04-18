from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'ordered', 'total_paid', 'created_at')
    list_filter = ('status', 'ordered')
    search_fields = ('user__username', 'shipping_name', 'shipping_address')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'price', 'order')
    search_fields = ('product__product_name',)


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'created_at', 'note')
    list_filter = ('status', 'created_at')
    search_fields = ('order__id', 'note')
    readonly_fields = ('created_at', 'updated_at')
