from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Dashboard
    path('', views.admin_dashboard, name='index'),
    
    # Products
    path('products/', views.products_manage, name='products'),
    path('products/edit/<uuid:product_id>/', views.product_edit, name='product_edit'),
    path('products/delete/<uuid:product_id>/', views.product_delete, name='product_delete'),
    path('products/status/<str:is_active>/', views.products_by_status, name='products_by_status'),
    path('products/low-stock/', views.products_low_stock, name='products_low_stock'),
    
    # Categories
    path('categories/', views.categories_manage, name='categories'),
    path('categories/edit/<uuid:category_id>/', views.category_edit, name='category_edit'),
    path('categories/delete/<uuid:category_id>/', views.category_delete, name='category_delete'),
    
    # Orders
    path('orders/', views.orders_manage, name='orders'),
    path('orders/status/<uuid:order_id>/', views.order_update_status, name='order_status'),
    path('orders/filter/<str:status>/', views.orders_by_status, name='orders_by_status'),
    path('vendors/pending/', views.pending_vendor_requests, name='pending_vendors'),
    path('vendors/<uuid:profile_id>/', views.pending_vendor_detail, name='pending_vendor_detail'),
    path('vendors/approve/<uuid:profile_id>/', views.approve_vendor, name='approve_vendor'),
    path('vendors/reject/<uuid:profile_id>/', views.reject_vendor, name='reject_vendor'),
]
