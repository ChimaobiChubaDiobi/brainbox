from django.db import models

class DeliveryZone(models.Model):
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    zone = models.CharField(max_length=100)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_days_min = models.PositiveIntegerField()
    estimated_days_max = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'delivery_zones'
        verbose_name_plural = "Delivery Zones"
        unique_together = ('state', 'city', 'zone')

    def __str__(self):
        return f"{self.city}, {self.state}"

class PickupStation(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    address = models.TextField()
    phone_number = models.CharField(max_length=20)
    operating_hours = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    capacity = models.IntegerField(default=100)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=150.00)
    
    class Meta:
        db_table = 'pickup_stations'
    
    def __str__(self):
        return f"{self.name} - {self.city}"