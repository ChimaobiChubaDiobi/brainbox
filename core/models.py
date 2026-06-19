from django.db import models
from django.conf import settings
from django.utils import timezone

class BannerManager(models.Manager):
    def active_banners(self):
        now = timezone.now()
        return self.filter(start_date__lte=now, end_date__gte=now).order_by('display_order')

class Banner(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to='banners/')
    target_url = models.URLField()
    button_text = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    display_order = models.PositiveIntegerField(default=0)

    objects = BannerManager()
    class Meta:
        db_table = 'banners'
        ordering = ['display_order']

    def __str__(self):
        return self.title

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('ORDER', 'Order Update'),
        ('PAYMENT', 'Payment Update'),
        ('PROMO', 'Promotional'),
        ('GENERAL', 'General')
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        verbose_name_plural = 'Notifications'
        ordering = ['-created']

    def __str__(self):
        return f"Notification for {self.user.email}: {self.message[:30]}"

class DataRecoveryRequest(models.Model):
    customer_name = models.CharField(max_length=255)
    device_name = models.CharField(max_length=255)
    issue_description = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recovery request from {self.customer_name} for {self.device_name}"
