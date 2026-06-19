from django.contrib import admin
from .models import Banner, Notification, DataRecoveryRequest

@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'display_order')
    list_filter = ('start_date', 'end_date')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'is_read', 'created')
    list_filter = ('type', 'is_read')

@admin.register(DataRecoveryRequest)
class DataRecoveryRequestAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'device_name', 'submitted_at')
