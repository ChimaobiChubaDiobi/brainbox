from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.cart_detail, name='cart_detail'),
    path('drawer/', views.cart_drawer, name='cart_drawer'),
    path('add/', views.cart_add, name='cart_add'),
    path('update/<int:item_id>/', views.cart_update, name='cart_update'),
    path('remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment-hub/<str:order_number>/', views.payment_hub, name='payment_hub'),
    path('payment-hub/<str:order_number>/confirm/', views.payment_hub_confirm, name='payment_hub_confirm'),
    path('success/<str:order_number>/', views.checkout_success, name='checkout_success'),
    path('invoice/<str:order_number>/', views.generate_invoice, name='generate_invoice'),
    path('history/', views.orders, name='orders'),
    path('detail/<str:order_number>/', views.order_detail, name='order_detail'),
    path('track/<int:order_id>/', views.track_order, name='track_order'),
]
