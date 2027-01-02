from django.db.models import Prefetch
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Banner, DataRecoveryRequest
from store.models import Category, Product, ProductImage, ProductVariant


# The catalogue can open a department before the first delivery arrives.
DEPARTMENTS = (
    ('laptops', 'Laptops', 'home/laptop.svg'),
    ('smartphones', 'Smartphones', 'ecommax/cat-2.png'),
    ('tablets', 'Tablets', 'ecommax/cat-1.png'),
    ('gaming', 'Gaming', 'ecommax/cat-3.png'),
    ('smartwatches', 'Smartwatches', 'ecommax/cat-5.png'),
    ('headphones', 'Headphones', 'ecommax/cat7.png'),
    ('cameras', 'Cameras', 'ecommax/cat-4.png'),
    ('earbuds', 'Earbuds', 'ecommax/earpod.png'),
    ('speakers', 'Speakers', 'ecommax/bluetooth-speaker.png'),
    ('drones', 'Drones', 'ecommax/cat-6.png'),
)


def index(request):
    products = Product.objects.filter(is_active=True, category__is_active=True)
    stocked = Category.objects.filter(
        is_active=True, products__is_active=True,
        products__variants__is_active=True, products__variants__stock__gt=0,
    ).distinct()
    departments = {
        slug: {'slug': slug, 'name': name, 'image': 'images/' + image}
        for slug, name, image in DEPARTMENTS
    }
    for category in stocked:
        item = departments.setdefault(category.slug, {'slug': category.slug})
        item.update(name=category.name, available=True, photo=category.image)

    recent_products = products.select_related('brand', 'category').prefetch_related(
        Prefetch('images', queryset=ProductImage.objects.order_by('-is_primary', 'order')),
        Prefetch('variants', queryset=ProductVariant.objects.filter(
            is_active=True, stock__gt=0,
        ).order_by('additional_price'), to_attr='options'),
    ).order_by('-created_at')[:8]
    saved_products = set()
    if request.user.is_authenticated:
        saved_products = set(request.user.wishlist.filter(
            product__in=recent_products,
        ).values_list('product_id', flat=True))

    context = {
        'banners': Banner.objects.active_banners().filter(is_active=True).exclude(image=''),
        'departments': departments,
        'macbook': products.filter(
            slug='macbook-pro-16-m2-pro', variants__is_active=True, variants__stock__gt=0,
        ).first(),
        'recent_products': recent_products,
        'saved_products': saved_products,
    }
    return render(request, 'core/index.html', context)


def about(request):
    return render(request, 'core/about.html')

def contact(request):
    return render(request, 'core/contact.html')

def data_recovery(request):
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        device_name = request.POST.get('device_name')
        issue_description = request.POST.get('issue_description')

        if customer_name and device_name and issue_description:
            DataRecoveryRequest.objects.create(
                customer_name=customer_name,
                device_name=device_name,
                issue_description=issue_description
            )
            messages.success(request, "Your data recovery request has been submitted successfully! We will contact you soon.")
            return redirect('core:data_recovery')
        else:
            messages.error(request, "Please fill in all fields.")
            
    return render(request, 'core/data_recovery.html')
