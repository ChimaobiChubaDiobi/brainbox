from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.shop_catalog, name='catalog'),
    path('filter/', views.product_filter, name='filter'),
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('wishlist/', views.wishlist_detail, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.wishlist_toggle, name='wishlist_toggle'),
]
