import uuid
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='carts')
    session_key = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if not self.user and not self.session_key:
            raise ValidationError("A cart must have either a user or a session_key.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.user:
            return f"Cart of User: {self.user.email}"
        return f"Guest Cart: {self.session_key}"
        
    class Meta:
        db_table = 'carts'
    
    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())
    
    @property
    def subtotal(self):
        return sum(item.total_price for item in self.items.all())
    
class CartItem(models.Model):
    
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey('store.ProductVariant', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'cart_items'
    
    @property
    def total_price(self):
        return self.price * self.quantity
    
    @property
    def total_compare_price(self):
        if self.variant.compare_price:
            return self.variant.compare_price * self.quantity
        return 0
    
    def __str__(self):
        return f"{self.quantity} x {self.variant.sku} in {self.cart}"

class Coupon(models.Model):
    DISCOUNT_TYPES = [
        ('FIXED', 'Fixed Amount'),
        ('PERCENTAGE', 'Percentage'),
    ]

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    max_uses = models.PositiveIntegerField()
    per_user_limit = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        self.code = self.code.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} ({self.discount_type}: {self.discount_value})"

class CouponUsage(models.Model):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coupon_usages')

    class Meta:
        verbose_name_plural = "Coupon Usages"

    def __str__(self):
        return f"{self.user.email} used {self.coupon.code}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING_PAYMENT', 'Pending Payment'),
        ('PAYMENT_CONFIRMED', 'Payment Confirmed'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    DELIVERY_METHODS = [
        ('HOME', 'Home Delivery'),
        ('PICKUP', 'Pickup Station'),
    ]

    order_number = models.CharField(max_length=32, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    delivery_method = models.CharField(max_length=10, choices=DELIVERY_METHODS)
    delivery_address = models.ForeignKey('accounts.UserAddress', on_delete=models.SET_NULL, null=True, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_applied = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING_PAYMENT')
    tracking_number = models.CharField(max_length=100, blank=True)
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Invoice
    invoice_pdf = models.FileField(upload_to='invoices/', null=True, blank=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
    def items_summary(self):
        return ", ".join([f"{item.quantity}x {item.product_name}" for item in self.items.all()])    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__original_status = self.status

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = uuid.uuid4().hex
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.order_number} ({self.status})"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    variant = models.ForeignKey('store.ProductVariant', on_delete=models.SET_NULL, null=True, blank=True)
    vendor = models.ForeignKey('accounts.Vendor', on_delete=models.SET_NULL, null=True)
    variant_name = models.CharField(max_length=100, blank=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    class Meta:
        db_table = 'order_items'
    
    def save(self, *args, **kwargs):
        self.total = self.price * self.quantity
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.quantity} x {self.product_name} in Order {self.order.order_number}"

class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=50, default='bank_transfer')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=[('PENDING', 'Pending'), ('CONFIRMED', 'Confirmed'), ('FAILED', 'Failed'),('CANCELLED', 'Cancelled'),('REFUNDED', 'Refunded')], default='PENDING')
    transaction_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)
        
    def __str__(self):
        return f"Payment of {self.amount} for Order {self.order.order_number} ({self.status})"


# Twilio SMS shipment alerts signal
@receiver(post_save, sender=Order)
def send_shipment_sms(sender, instance, **kwargs):
    # Fire ONLY when status transitions to SHIPPED
    original_status = getattr(instance, '_Order__original_status', None)
    if instance.status == 'SHIPPED' and original_status != 'SHIPPED':
        from twilio.rest import Client
        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            client.messages.create(
                body=f"Brainbox Gadgets: Your order {instance.order_number} has been shipped! Thank you for your purchase.",
                from_=settings.TWILIO_PHONE_NUMBER,
                to=instance.customer_phone
            )
        except Exception:
            pass
