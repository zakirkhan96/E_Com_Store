from django.urls import path
from . import views

app_name = 'product'

urlpatterns = [
    path('', views.product_list, name='list'),
    path('category/<slug:category_slug>/', views.product_list, name='category'),
    path('product/<slug:slug>/', views.product_detail, name='detail'),
    path('vendor/products/', views.vendor_products, name='vendor_products'),
    path('vendor/product/add/', views.vendor_product_add, name='vendor_product_add'),
    path('vendor/product/<uuid:product_id>/edit/', views.vendor_product_edit, name='vendor_product_edit'),
    path('vendor/product/<uuid:product_id>/delete/', views.vendor_product_delete, name='vendor_product_delete'),
]
