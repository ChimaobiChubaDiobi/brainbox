from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, F
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, ProductVariant, Brand, Category, Wishlist, Review

def shop_catalog(request):
    brands = Brand.objects.all()
    categories = Category.objects.all()
    
    # Extract unique attribute values for filters
    variants = ProductVariant.objects.filter(product__is_active=True)
    
    # Collect unique attributes from JSON fields for dynamic filters
    rams = set()
    storages = set()
    conditions = set()
    
    for v in variants:
        if isinstance(v.attributes, dict):
            if 'ram' in v.attributes:
                rams.add(v.attributes['ram'])
            if 'storage' in v.attributes:
                storages.add(v.attributes['storage'])
            if 'condition' in v.attributes:
                conditions.add(v.attributes['condition'])
                
    page = request.GET.get('page', 1)
    paginator = Paginator(variants, 12)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
                
    context = {
        'brands': brands,
        'categories': categories,
        'rams': sorted(list(rams)),
        'storages': sorted(list(storages)),
        'conditions': sorted(list(conditions)),
        'variants': variants,
        'page_obj': page_obj,
    }
    return render(request, 'store/shop.html', context)

def product_filter(request):
    brand_slug = request.GET.get('brand')
    category_slug = request.GET.get('category')
    ram = request.GET.get('ram')
    storage = request.GET.get('storage')
    condition = request.GET.get('condition')
    search_query = request.GET.get('search')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    sort_by = request.GET.get('sort_by')
    
    variants = ProductVariant.objects.filter(product__is_active=True)
    
    if brand_slug:
        variants = variants.filter(product__brand__slug=brand_slug)
        
    if category_slug:
        variants = variants.filter(product__category__slug=category_slug)
        
    if ram:
        variants = variants.filter(attributes__ram=ram)
        
    if storage:
        variants = variants.filter(attributes__storage=storage)
        
    if condition:
        variants = variants.filter(attributes__condition=condition)
        
    if search_query:
        variants = variants.filter(
            Q(product__title__icontains=search_query) |
            Q(sku__icontains=search_query) |
            Q(product__description__icontains=search_query)
        )
        
    variants = variants.annotate(calc_total_price=F('product__price') + F('additional_price'))

    if min_price and max_price:
        try:
            variants = variants.filter(calc_total_price__gte=float(min_price), calc_total_price__lte=float(max_price))
        except ValueError:
            pass
            
    if sort_by == 'price_low':
        variants = variants.order_by('calc_total_price')
    elif sort_by == 'price_high':
        variants = variants.order_by('-calc_total_price')
    elif sort_by == 'latest':
        variants = variants.order_by('-product__created_at')
        
    variants = variants.distinct()
    
    # Pagination (12 items per page)
    page = request.GET.get('page', 1)
    paginator = Paginator(variants, 12)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
        
    context = {
        'page_obj': page_obj,
        'variants': variants, # Keep for backwards compatibility if needed elsewhere
    }
    
    # If HTMX request, return partial template
    if request.htmx:
        return render(request, 'store/partials/product_list_partial.html', context)
        
    # Otherwise fallback (e.g. initial load or direct navigation)
    brands = Brand.objects.all()
    categories = Category.objects.all()
    rams = set()
    storages = set()
    conditions = set()
    all_vars = ProductVariant.objects.filter(product__is_active=True)
    for v in all_vars:
        if isinstance(v.attributes, dict):
            if 'ram' in v.attributes:
                rams.add(v.attributes['ram'])
            if 'storage' in v.attributes:
                storages.add(v.attributes['storage'])
            if 'condition' in v.attributes:
                conditions.add(v.attributes['condition'])
                
    context.update({
        'brands': brands,
        'categories': categories,
        'rams': sorted(list(rams)),
        'storages': sorted(list(storages)),
        'conditions': sorted(list(conditions)),
    })
    return render(request, 'store/shop.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be signed in to leave a review.")
            return redirect('account_login')
            
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '')
        
        if rating:
            try:
                Review.objects.update_or_create(
                    product=product,
                    user=request.user,
                    defaults={'rating': int(rating), 'comment': comment}
                )
                messages.success(request, "Thank you for your review!")
            except Exception:
                messages.error(request, "Could not submit review.")
        return redirect('store:product_detail', slug=slug)
        
    variants = product.variants.all()
    primary_image = product.images.filter(is_primary=True).first() or product.images.first()
    other_images = product.images.exclude(pk=getattr(primary_image, 'pk', None))
    reviews = product.reviews.all().select_related('user')
    
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        
    context = {
        'product': product,
        'variants': variants,
        'primary_image': primary_image,
        'other_images': other_images,
        'reviews': reviews,
        'in_wishlist': in_wishlist,
    }
    return render(request, 'store/product_detail.html', context)

@login_required
def wishlist_detail(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    # Fetch primary images for all products in wishlist
    for item in wishlist_items:
        item.product.primary_image = item.product.images.filter(is_primary=True).first() or item.product.images.first()
        # Fetch first variant for pricing
        item.product.first_variant = item.product.variants.first()
        
    return render(request, 'store/wishlist.html', {'wishlist_items': wishlist_items})

@login_required
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product)
    
    if wishlist_item.exists():
        wishlist_item.delete()
        messages.success(request, f"Removed {product.title} from your wishlist.")
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f"Added {product.title} to your wishlist.")
        
    if request.htmx:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        return render(request, 'store/partials/wishlist_button.html', {
            'product': product,
            'in_wishlist': in_wishlist
        })
        
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('store:shop_catalog')
