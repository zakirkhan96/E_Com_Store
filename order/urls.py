from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('history/', views.order_history, name='history'),
    path('detail/<uuid:order_id>/', views.order_detail, name='detail'),
    path('track/<uuid:order_id>/', views.order_tracking, name='track'),
]
