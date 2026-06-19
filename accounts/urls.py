from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.overview, name='overview'),
    path('inbox/', views.inbox, name='inbox'),
    path('reviews/', views.reviews, name='reviews'),
    path('followed-sellers/', views.followed_sellers, name='followed_sellers'),
    path('recently-viewed/', views.recently_viewed, name='recently_viewed'),
    path('settings/', views.settings, name='settings'),
    path('address-book/', views.address_book, name='address_book'),
    path('newsletter/', views.newsletter, name='newsletter'),
    
    # API endpoints for address management
    path('api/address/add/', views.add_address_api, name='add_address_api'),
    path('api/address/<int:address_id>/', views.get_address_api, name='get_address_api'),
    path('api/address/<int:address_id>/update/', views.update_address_api, name='update_address_api'),
    path('api/address/<int:address_id>/set-default/', views.set_default_address_api, name='set_default_address_api'),
    path('api/address/<int:address_id>/delete/', views.delete_address_api, name='delete_address_api'),
]
