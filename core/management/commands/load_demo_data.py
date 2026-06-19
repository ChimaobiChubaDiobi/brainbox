import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from logistics.models import DeliveryZone, PickupStation
from store.models import Category, Brand, Product, ProductVariant, Wishlist, Review, ProductImage
from core.models import Banner, Notification, DataRecoveryRequest
from orders.models import Coupon, CouponUsage, Cart, CartItem, Order, OrderItem, Payment
from accounts.models import UserAddress, Vendor
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Load sample/demo data into Brainbox Gadgets database for testing'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing data...')
        
        # Delete models that have foreign key restrictions or dependencies
        Payment.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        CartItem.objects.all().delete()
        Cart.objects.all().delete()
        UserAddress.objects.all().delete()
        Notification.objects.all().delete()
        DataRecoveryRequest.objects.all().delete()
        Wishlist.objects.all().delete()
        Review.objects.all().delete()
        ProductImage.objects.all().delete()
        
        CouponUsage.objects.all().delete()
        Coupon.objects.all().delete()
        Banner.objects.all().delete()
        ProductVariant.objects.all().delete()
        Product.objects.all().delete()
        Brand.objects.all().delete()
        Category.objects.all().delete()
        PickupStation.objects.all().delete()
        DeliveryZone.objects.all().delete()

        self.stdout.write('Creating Delivery Zones & Pickup Stations...')
        mainland = DeliveryZone.objects.create(
            state='Lagos',
            city='Ikeja',
            zone='Mainland',
            delivery_fee=1500.00,
            estimated_days_min=1,
            estimated_days_max=3
        )
        island = DeliveryZone.objects.create(
            state='Lagos',
            city='Lekki',
            zone='Island',
            delivery_fee=2500.00,
            estimated_days_min=1,
            estimated_days_max=2
        )
        PickupStation.objects.create(
            name='Ikeja Hub',
            code='IKJ-01',
            state='Lagos',
            city='Ikeja',
            address='12 Computer Village, Ikeja, Lagos',
            phone_number='+2348000000001',
            latitude=6.5966,
            longitude=3.3364,
            operating_hours='Mon-Sat: 8am - 6pm',
            delivery_fee=1000.00
        )
        PickupStation.objects.create(
            name='Lekki Hub',
            code='LKK-01',
            state='Lagos',
            city='Lekki',
            address='Block 10, Admiralty Way, Lekki Phase 1, Lagos',
            phone_number='+2348000000002',
            latitude=6.4360,
            longitude=3.4800,
            operating_hours='Mon-Fri: 9am - 7pm',
            delivery_fee=1500.00
        )

        self.stdout.write('Creating Categories & Brands...')
        laptops = Category.objects.create(name='Laptops', slug='laptops')
        accessories = Category.objects.create(name='Accessories', slug='accessories')
        
        lenovo = Brand.objects.create(name='Lenovo', slug='lenovo')
        apple = Brand.objects.create(name='Apple', slug='apple')
        dell = Brand.objects.create(name='Dell', slug='dell')

        self.stdout.write('Creating Vendor...')
        User = get_user_model()
        vendor_user, _ = User.objects.get_or_create(
            username='demovendor', 
            defaults={'email': 'vendor@demo.com', 'is_vendor': True, 'first_name': 'Demo', 'last_name': 'Vendor'}
        )
        vendor_user.set_password('demopass123')
        vendor_user.save()
        
        demo_vendor, _ = Vendor.objects.get_or_create(
            user=vendor_user,
            defaults={
                'store_name': 'Brainbox Official Store',
                'phone': '+2348000000000',
                'email': 'vendor@demo.com',
                'address': '12 Tech Hub, Lagos',
                'is_verified': True,
                'is_active': True
            }
        )

        self.stdout.write('Creating Products & Variants...')
        # Product 1
        p1 = Product.objects.create(
            title='ThinkPad X1 Carbon Gen 10',
            slug='thinkpad-x1-carbon-gen-10',
            category=laptops,
            brand=lenovo,
            vendor=demo_vendor,
            price=1200000.00,
            description='The ultimate business ultrabook. Crafted with premium carbon fiber, featuring 12th Gen Intel Core processors and gorgeous display options.'
        )
        ProductVariant.objects.create(
            product=p1,
            name='Standard',
            sku='TP-X1-01',
            additional_price=0.00,
            stock=5,
            attributes={"ram": "16GB", "storage": "512GB SSD", "condition": "Brand New"}
        )
        ProductVariant.objects.create(
            product=p1,
            name='Pro',
            sku='TP-X1-02',
            additional_price=150000.00,
            stock=3,
            attributes={"ram": "32GB", "storage": "1TB SSD", "condition": "Brand New"}
        )

        # Product 2
        p2 = Product.objects.create(
            title='MacBook Pro 16 M2 Pro',
            slug='macbook-pro-16-m2-pro',
            category=laptops,
            brand=apple,
            vendor=demo_vendor,
            price=2100000.00,
            description='Supercharged by M2 Pro. Featuring breathtaking battery life, a stunning Liquid Retina XDR display, and all the ports you need.'
        )
        ProductVariant.objects.create(
            product=p2,
            name='Standard',
            sku='MBP-16-01',
            additional_price=0.00,
            stock=2,
            attributes={"ram": "16GB", "storage": "512GB SSD", "condition": "Brand New"}
        )

        # Product 3
        p3 = Product.objects.create(
            title='Dell XPS 15 9520',
            slug='dell-xps-15-9520',
            category=laptops,
            brand=dell,
            vendor=demo_vendor,
            price=1450000.00,
            description='Perfect balance of power and portability. 15.6-inch display, CNC aluminum chassis, and discrete NVIDIA RTX graphics.'
        )
        ProductVariant.objects.create(
            product=p3,
            name='Standard',
            sku='XPS-15-01',
            additional_price=0.00,
            stock=4,
            attributes={"ram": "16GB", "storage": "512GB SSD", "condition": "Used-Tested"}
        )

        self.stdout.write('Creating Banners...')
        Banner.objects.create(
            title='Season Opening Sale - 10% Off All Laptops',
            target_url='/shop/',
            start_date=timezone.now() - datetime.timedelta(days=1),
            end_date=timezone.now() + datetime.timedelta(days=30),
            display_order=1
        )
        self.stdout.write('Creating Coupons...')
        Coupon.objects.create(
            code='WELCOME10',
            discount_type='PERCENTAGE',
            discount_value=10.00,
            min_order_amount=500000.00,
            valid_from=timezone.now() - datetime.timedelta(days=1),
            valid_to=timezone.now() + datetime.timedelta(days=30),
            max_uses=100,
            per_user_limit=1
        )
        Coupon.objects.create(
            code='FIXED50K',
            discount_type='FIXED',
            discount_value=50000.00,
            min_order_amount=1000000.00,
            valid_from=timezone.now() - datetime.timedelta(days=1),
            valid_to=timezone.now() + datetime.timedelta(days=30),
            max_uses=100,
            per_user_limit=1
        )

        self.stdout.write(self.style.SUCCESS('Successfully loaded demo data!'))
