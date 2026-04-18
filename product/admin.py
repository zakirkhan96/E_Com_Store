from django.contrib import admin
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('category_name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'vendor', 'category', 'price', 'stock', 'is_active')
    list_filter = ('category', 'vendor', 'is_active')
    search_fields = ('product_name', 'vendor__username', 'category__category_name')
    prepopulated_fields = {'slug': ('product_name',)}


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'image')
