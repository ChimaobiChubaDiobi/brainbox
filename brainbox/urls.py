from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse

def chrome_devtools(request):
    return JsonResponse({})


urlpatterns = [
    path('admin/', admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("auth/", include("dj_rest_auth.urls")),
    path("auth/registration/", include("dj_rest_auth.registration.urls")),
    path('.well-known/appspecific/com.chrome.devtools.json', chrome_devtools, name='chrome_devtools'),

    # App URLs
    path('', include('core.urls')),
    path('shop/', include('store.urls')),
    path('cart/', include('orders.urls')),
    path('accounts/profile/', include('accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
