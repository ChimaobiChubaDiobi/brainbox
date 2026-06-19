from django.contrib import admin
from .models import DeliveryZone, PickupStation

@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ('zone', 'city', 'state', 'delivery_fee', 'is_active')
    list_filter = ('state', 'city', 'is_active')

@admin.register(PickupStation)
class PickupStationAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'city', 'state', 'delivery_fee', 'is_active')
    list_filter = ('state', 'city', 'is_active')
