import os
import random
import uuid
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from store.models import Category, Brand, Product, ProductVariant, ProductImage

class Command(BaseCommand):
    help = 'Seeds the database with sample categories, brands, products, and variants.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Clearing existing data...'))
        
        # Clear existing
        ProductImage.objects.all().delete()
        ProductVariant.objects.all().delete()
        Product.objects.all().delete()
        Brand.objects.all().delete()
        Category.objects.all().delete()
        
        self.stdout.write(self.style.SUCCESS('Cleared.'))

        # Categories
        cat_names = [
            'Game Console', 'Camera', 'Smartwatch', 'Drone & Flycam', 
            'Audio', 'Computer', 'Earbuds', 'Speaker', 'Laptops'
        ]
        categories = {}
        for name in cat_names:
            slug = name.lower().replace(' & ', '-').replace(' ', '-')
            cat = Category.objects.create(name=name, slug=slug)
            categories[name] = cat
        self.stdout.write(self.style.SUCCESS(f'Created {len(categories)} categories.'))

        # Brands
        brand_names = ['Apple', 'Sony', 'Bose', 'DJI', 'Lenovo', 'Dell', 'Samsung', 'Logitech', 'Nintendo', 'Microsoft']
        brands = {}
        for name in brand_names:
            slug = name.lower().replace(' ', '-')
            brand = Brand.objects.create(name=name, slug=slug)
            brands[name] = brand
        self.stdout.write(self.style.SUCCESS(f'Created {len(brands)} brands.'))

        # Sample Products data
        product_data = [
            # Laptops & Computers
            {"title": "ThinkPad X1 Carbon Gen 10", "category": "Laptops", "brand": "Lenovo", "price": 1250.00, "desc": "Core i7 | 16GB RAM | 512GB SSD | Brand New. The ultimate business laptop."},
            {"title": "Macbook Pro 16", "category": "Laptops", "brand": "Apple", "price": 2499.00, "desc": "M2 Max Chip, 32GB RAM, 1TB SSD. 2K Fullview Touch Display. Built for professionals."},
            {"title": "XPS 15 High Performance", "category": "Laptops", "brand": "Dell", "price": 1899.00, "desc": "Intel Core i9, RTX 4070, 32GB RAM, 1TB NVMe. Stunning 4K OLED display."},
            {"title": "iMac 24-inch", "category": "Computer", "brand": "Apple", "price": 1299.00, "desc": "M1 chip, beautifully thin design, stunning 4.5K Retina display."},
            
            # Game Consoles
            {"title": "PlayStation 5 Console", "category": "Game Console", "brand": "Sony", "price": 499.99, "desc": "Experience lightning-fast loading with an ultra-high speed SSD."},
            {"title": "Xbox Series X", "category": "Game Console", "brand": "Microsoft", "price": 499.99, "desc": "The fastest, most powerful Xbox ever. True 4K gaming."},
            {"title": "Nintendo Switch OLED", "category": "Game Console", "brand": "Nintendo", "price": 349.99, "desc": "Play at home on the TV or on-the-go with a vibrant 7-inch OLED screen."},
            {"title": "Wireless Gaming Controller", "category": "Game Console", "brand": "Sony", "price": 69.99, "desc": "Haptic feedback, adaptive triggers, and a built-in microphone."},
            
            # Audio & Earbuds
            {"title": "Bose QuietComfort 45", "category": "Audio", "brand": "Bose", "price": 329.00, "desc": "Iconic quiet. Comfort. And sound. Wireless noise cancelling headphones."},
            {"title": "AirPods Pro (2nd Gen)", "category": "Earbuds", "brand": "Apple", "price": 249.00, "desc": "Up to 2x more Active Noise Cancellation, plus Adaptive Transparency."},
            {"title": "Sony WH-1000XM5", "category": "Audio", "brand": "Sony", "price": 398.00, "desc": "Industry leading noise canceling with two processors and 8 microphones."},
            {"title": "Galaxy Buds2 Pro", "category": "Earbuds", "brand": "Samsung", "price": 229.99, "desc": "Excellent 24-bit hi-fi audio and intelligent active noise cancellation."},
            
            # Speakers
            {"title": "Bamboo Smart Speaker", "category": "Speaker", "brand": "Bose", "price": 149.00, "desc": "Dual-Speaker True sound. Sound that speaks for itself. Built-in voice assistants."},
            {"title": "Logitech MX Sound", "category": "Speaker", "brand": "Logitech", "price": 99.99, "desc": "Premium Bluetooth speakers with excellent stereo sound for your desk."},
            
            # Smartwatch
            {"title": "Apple Watch Series 8", "category": "Smartwatch", "brand": "Apple", "price": 399.00, "desc": "Advanced health sensors and apps, so you can take an ECG, measure heart rate."},
            {"title": "Galaxy Watch 5 Pro", "category": "Smartwatch", "brand": "Samsung", "price": 449.00, "desc": "Your guide to adventure with route tracking and longest lasting battery."},
            
            # Camera & Drones
            {"title": "DJI Mini 3 Pro", "category": "Drone & Flycam", "brand": "DJI", "price": 759.00, "desc": "Lightweight and foldable camera drone with 4K HDR video and obstacle sensing."},
            {"title": "Sony Alpha a7 IV", "category": "Camera", "brand": "Sony", "price": 2498.00, "desc": "33MP full-frame mirrorless camera with outstanding autofocus and 4K 60p video."},
            {"title": "DJI Action 3", "category": "Camera", "brand": "DJI", "price": 329.00, "desc": "4K HDR Action camera with super-wide FOV and HorizonSteady."},
            
            # Misc
            {"title": "Audio Nova A12 Smartphone", "category": "Smartwatch", "brand": "Samsung", "price": 286.00, "desc": "Factory Unlocked 4G/LTE Smartphone. Great battery and camera."},
            {"title": "Apple Vision Pro", "category": "Audio", "brand": "Apple", "price": 3499.00, "desc": "A new dimension for entertainment. Seamlessly blend digital content with your physical space."},
        ]

        images_dir = os.path.join(settings.BASE_DIR, 'static', 'images', 'ecommax')
        
        # Get list of images available (filter mostly to product images, not banners or avatars if possible)
        available_images = []
        if os.path.exists(images_dir):
            available_images = [
                f for f in os.listdir(images_dir) 
                if (f.endswith('.jpg') or f.endswith('.png')) and 'banner' not in f and 'avatar' not in f and 'cat' not in f and 'persion' not in f
            ]
        
        self.stdout.write(self.style.WARNING(f'Found {len(available_images)} images to use.'))
        
        created_products = 0
        for p in product_data:
            slug = p['title'].lower().replace(' ', '-').replace('(', '').replace(')', '') + '-' + str(uuid.uuid4())[:6]
            
            product = Product.objects.create(
                title=p['title'],
                slug=slug,
                category=categories[p['category']],
                brand=brands[p['brand']],
                base_price=Decimal(str(p['price'])),
                description=p['desc'],
                is_active=True
            )
            
            # Add Variant
            ProductVariant.objects.create(
                product=product,
                sku=f"{p['brand'][:3].upper()}-{str(uuid.uuid4())[:8].upper()}",
                additional_price=Decimal('0.00'),
                stock=random.randint(5, 50),
                attributes={"Color": random.choice(["Black", "Silver", "White", "Grey"])}
            )
            
            # Add random image
            if available_images:
                img_name = random.choice(available_images)
                img_path = os.path.join(images_dir, img_name)
                
                with open(img_path, 'rb') as f:
                    pi = ProductImage(product=product, is_primary=True)
                    pi.image.save(img_name, ContentFile(f.read()), save=True)
                    
                # Optionally add a second image
                if random.random() > 0.5:
                    img_name2 = random.choice(available_images)
                    img_path2 = os.path.join(images_dir, img_name2)
                    with open(img_path2, 'rb') as f:
                        pi2 = ProductImage(product=product, is_primary=False)
                        pi2.image.save(img_name2, ContentFile(f.read()), save=True)
            
            created_products += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded database with {created_products} products!'))
