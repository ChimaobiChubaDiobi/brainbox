import urllib.parse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import Cart, CartItem, Order, OrderItem, Payment, Coupon, CouponUsage
from store.models import ProductVariant
from logistics.models import DeliveryZone, PickupStation

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False

def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        session_key = request.session.session_key
        if session_key:
            guest_carts = Cart.objects.filter(session_key=session_key)
            for guest_cart in guest_carts:
                for item in guest_cart.items.all():
                    existing_item = cart.items.filter(variant=item.variant).first()
                    if existing_item:
                        existing_item.quantity += item.quantity
                        existing_item.save()
                    else:
                        item.cart = cart
                        item.save()
                guest_cart.delete()
        return cart
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
        return cart

def cart_detail(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('variant__product')
    subtotal = sum(item.variant.total_price * item.quantity for item in items)
    context = {
        'cart': cart,
        'items': items,
        'subtotal': subtotal,
    }
    return render(request, 'orders/cart.html', context)

def cart_drawer(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('variant__product')
    subtotal = sum(item.variant.total_price * item.quantity for item in items)
    
    # Calculate free shipping progress (e.g. threshold 500,000 NGN)
    # Adjust this logic if needed. Let's make it 200,000 for demo.
    free_shipping_threshold = 200000
    progress_percentage = min(100, (subtotal / free_shipping_threshold) * 100) if free_shipping_threshold else 100
    amount_away = max(0, free_shipping_threshold - subtotal)
    
    context = {
        'cart': cart,
        'items': items,
        'subtotal': subtotal,
        'free_shipping_threshold': free_shipping_threshold,
        'progress_percentage': progress_percentage,
        'amount_away': amount_away,
    }
    return render(request, 'orders/partials/cart_drawer_partial.html', context)

def cart_add(request):
    if request.method == 'POST':
        variant_id = request.POST.get('variant_id')
        quantity = int(request.POST.get('quantity', 1))
        
        variant = get_object_or_404(ProductVariant, id=variant_id)
        if variant.stock < quantity:
            messages.error(request, f"Sorry, only {variant.stock} units are available.")
            return redirect('store:product_detail', slug=variant.product.slug)
            
        cart = get_or_create_cart(request)
        item, created = CartItem.objects.get_or_create(
            cart=cart, 
            variant=variant,
            defaults={'price': variant.total_price}
        )
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()
        
        messages.success(request, f"Added {variant.product.title} to your cart.")
        
        if request.htmx:
            import time
            time.sleep(1)  # Artificial delay for UX
            
            items = cart.items.select_related('variant__product')
            subtotal = sum(i.variant.total_price * i.quantity for i in items)
            free_shipping_threshold = 200000
            progress_percentage = min(100, (subtotal / free_shipping_threshold) * 100) if free_shipping_threshold else 100
            amount_away = max(0, free_shipping_threshold - subtotal)
            response = render(request, 'orders/partials/cart_drawer_partial.html', {
                'cart': cart, 'items': items, 'subtotal': subtotal,
                'free_shipping_threshold': free_shipping_threshold,
                'progress_percentage': progress_percentage, 'amount_away': amount_away,
            })
            response['HX-Trigger'] = 'openCartDrawer'
            return response
            
        return redirect('orders:cart_detail')
    return redirect('store:shop_catalog')

def cart_update(request, item_id):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            if item.variant.stock >= quantity:
                item.quantity = quantity
                item.save()
            else:
                messages.error(request, f"Only {item.variant.stock} units are in stock.")
        else:
            item.delete()
            
    if request.htmx:
        items = cart.items.select_related('variant__product')
        subtotal = sum(i.variant.total_price * i.quantity for i in items)
        if request.GET.get('source') == 'drawer':
            free_shipping_threshold = 200000
            progress_percentage = min(100, (subtotal / free_shipping_threshold) * 100) if free_shipping_threshold else 100
            amount_away = max(0, free_shipping_threshold - subtotal)
            return render(request, 'orders/partials/cart_drawer_partial.html', {
                'cart': cart, 'items': items, 'subtotal': subtotal,
                'free_shipping_threshold': free_shipping_threshold,
                'progress_percentage': progress_percentage, 'amount_away': amount_away,
            })
        return render(request, 'orders/partials/cart_summary_partial.html', {
            'cart': cart,
            'items': items,
            'subtotal': subtotal
        })
    return redirect('orders:cart_detail')

def cart_remove(request, item_id):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()
    
    if request.htmx:
        items = cart.items.select_related('variant__product')
        subtotal = sum(i.variant.total_price * i.quantity for i in items)
        if request.GET.get('source') == 'drawer':
            free_shipping_threshold = 200000
            progress_percentage = min(100, (subtotal / free_shipping_threshold) * 100) if free_shipping_threshold else 100
            amount_away = max(0, free_shipping_threshold - subtotal)
            return render(request, 'orders/partials/cart_drawer_partial.html', {
                'cart': cart, 'items': items, 'subtotal': subtotal,
                'free_shipping_threshold': free_shipping_threshold,
                'progress_percentage': progress_percentage, 'amount_away': amount_away,
            })
        return render(request, 'orders/partials/cart_summary_partial.html', {
            'cart': cart,
            'items': items,
            'subtotal': subtotal
        })
    return redirect('orders:cart_detail')

def checkout(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('variant__product')
    
    if not items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('store:catalog')
        
    subtotal = sum(item.variant.total_price * item.quantity for item in items)
    zones = DeliveryZone.objects.all()
    pickup_stations = PickupStation.objects.all()
    
    discount = 0
    coupon_code = request.GET.get('coupon') or request.POST.get('coupon_code')
    coupon = None
    
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code.upper())
            now = timezone.now()
            if coupon.valid_from <= now <= coupon.valid_to:
                if subtotal >= coupon.min_order_amount:
                    usages_count = CouponUsage.objects.filter(coupon=coupon).count()
                    if usages_count < coupon.max_uses:
                        if request.user.is_authenticated:
                            user_usages = CouponUsage.objects.filter(coupon=coupon, user=request.user).count()
                            if user_usages < coupon.per_user_limit:
                                if coupon.discount_type == 'PERCENTAGE':
                                    discount = (coupon.discount_value / 100) * subtotal
                                else:
                                    discount = coupon.discount_value
                            else:
                                messages.error(request, "You have reached your limit for this coupon.")
                        else:
                            if coupon.discount_type == 'PERCENTAGE':
                                discount = (coupon.discount_value / 100) * subtotal
                            else:
                                discount = coupon.discount_value
                    else:
                        messages.error(request, "This coupon is fully redeemed.")
                else:
                    messages.error(request, f"Minimum order amount of ₦{coupon.min_order_amount} required.")
            else:
                messages.error(request, "This coupon has expired or is not yet valid.")
        except Coupon.DoesNotExist:
            messages.error(request, "Invalid coupon code.")
            
    shipping_fee = 0
    delivery_method = request.POST.get('delivery_method', 'HOME')
    
    if delivery_method == 'HOME':
        zone_id = request.POST.get('zone')
        if zone_id:
            zone = get_object_or_404(DeliveryZone, id=zone_id)
            shipping_fee = zone.delivery_fee
            
    total = subtotal + shipping_fee - discount
    if total < 0:
        total = 0
        
    if request.method == 'POST' and 'place_order' in request.POST:
        customer_email = request.POST.get('email')
        customer_phone = request.POST.get('phone')
        full_name = request.POST.get('full_name')
        address = request.POST.get('address')
        city = request.POST.get('city')
        station_id = request.POST.get('pickup_station')
        
        if not customer_email or not customer_phone or not full_name:
            messages.error(request, "Please fill in all contact details.")
            return redirect('orders:checkout')
            
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                customer_email=customer_email,
                customer_phone=customer_phone,
                delivery_method=delivery_method,
                subtotal=subtotal,
                shipping_fee=shipping_fee,
                discount_applied=discount,
                total_amount=total,
                status='PENDING_PAYMENT'
            )
            
            for item in items:
                specs_list = []
                for k, v in item.variant.attributes.items():
                    specs_list.append(f"{k.upper()}: {v}")
                specs_str = f" ({', '.join(specs_list)})" if specs_list else ""
                full_product_name = f"{item.variant.product.title}{specs_str}"
                
                OrderItem.objects.create(
                    order=order,
                    product_name=full_product_name,
                    price=item.variant.total_price,
                    quantity=item.quantity
                )
                
                if item.variant.stock < item.quantity:
                    raise ValidationError(f"Insufficient stock for {item.variant.sku}.")
                item.variant.stock -= item.quantity
                item.variant.save()
                
            Payment.objects.create(
                order=order,
                amount=total,
                status='PENDING'
            )
            
            if coupon and request.user.is_authenticated:
                CouponUsage.objects.create(coupon=coupon, user=request.user)
                
            cart.items.all().delete()
            
        return redirect('orders:payment_hub', order_number=order.order_number)
        
    context = {
        'items': items,
        'subtotal': subtotal,
        'zones': zones,
        'pickup_stations': pickup_stations,
        'discount': discount,
        'coupon': coupon,
        'shipping_fee': shipping_fee,
        'total': total,
        'delivery_method': delivery_method,
    }
    return render(request, 'orders/checkout.html', context)

def payment_hub(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    
    # Prefilled WhatsApp details
    invoice_url = request.build_absolute_uri(f"/cart/invoice/{order.order_number}/")
    base_wa = "https://wa.me/2348132920593"
    message_text = f"Order: {order.order_number} | Total: ₦{order.total_amount:,.2f} | Invoice: {invoice_url}"
    whatsapp_url = f"{base_wa}?text={urllib.parse.quote(message_text)}"
    
    context = {
        'order': order,
        'whatsapp_url': whatsapp_url,
        'invoice_url': invoice_url,
    }
    return render(request, 'orders/payment_hub.html', context)

def payment_hub_confirm(request, order_number):
    if request.method == 'POST':
        order = get_object_or_404(Order, order_number=order_number)
        order.status = 'AWAITING_CONFIRMATION'
        order.save()
        
        # Trigger mock/SMTP order received email
        try:
            send_mail(
                subject=f"Brainbox Gadgets Order {order.order_number} Placed",
                message=f"Hello,\n\nWe have received your order {order.order_number}. Once bank transfer alert is verified, we will dispatch shipment.",
                from_email="no-reply@brainboxgadgets.com",
                recipient_list=[order.customer_email],
                fail_silently=True
            )
        except Exception:
            pass
            
        return redirect('orders:checkout_success', order_number=order.order_number)
    return redirect('orders:payment_hub', order_number=order_number)

def checkout_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/checkout_success.html', {'order': order})

def generate_invoice(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    items = order.items.all()
    subtotal = sum(item.price * item.quantity for item in items)
    
    context = {
        'order': order,
        'items': items,
        'subtotal': subtotal,
        'date': timezone.now().date(),
    }
    
    html_string = render_to_string('orders/invoice_pdf.html', context)
    
    if WEASYPRINT_AVAILABLE:
        pdf = HTML(string=html_string).write_pdf()
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="invoice_{order.order_number}.pdf"'
        return response
        
    # Fallback to printer-friendly HTML if WeasyPrint is not installed
    return HttpResponse(html_string)

@login_required
def orders(request):
    """User orders list"""
    status_filter = request.GET.get('status', 'all')
    
    # Base queryset
    user_orders = Order.objects.filter(
        user=request.user
    ).select_related(
        'delivery_address', 
        'pickup_station'
    ).prefetch_related('items', 'payments').order_by('-created_at')
    
    # Apply filter
    if status_filter != 'all':
        user_orders = user_orders.filter(status=status_filter)
    
    # Calculate status counts
    status_counts = {
        'all': Order.objects.filter(user=request.user).count(),
        'pending': Order.objects.filter(user=request.user, status='pending').count(),
        'confirmed': Order.objects.filter(user=request.user, status='confirmed').count(),
        'shipped': Order.objects.filter(user=request.user, status='shipped').count(),
        'delivered': Order.objects.filter(user=request.user, status='delivered').count(),
        'cancelled': Order.objects.filter(user=request.user, status='cancelled').count(),
    }
    
    # Pagination
    paginator = Paginator(user_orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'orders': page_obj,
        'status_filter': status_filter,
        'status_counts': status_counts,
    }
    
    return render(request, 'accounts/orders.html', context)


@login_required
def order_detail(request, order_number):
    """Order detail view"""
    order = get_object_or_404(
        Order, 
        order_number=order_number, 
        user=request.user
    )
    
    order_items = order.items.select_related('variant', 'vendor').all()
    payment = getattr(order, 'payment', None)
    
    context = {
        'order': order,
        'order_items': order_items,
        'payment': payment,
    }
    
    return render(request, 'orders/order_detail.html', context)


@login_required
def track_order(request, order_id):
    """Track order status"""
    order = get_object_or_404(
        Order.objects.select_related('user'),
        id=order_id,
        user=request.user
    )
    
    # Return tracking information as JSON for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'order_number': order.order_number,
            'status': order.status,
            'status_display': order.get_status_display(),
            'tracking_number': order.tracking_number,
            'created_at': order.created_at.isoformat(),
            'confirmed_at': order.confirmed_at.isoformat() if order.confirmed_at else None,
            'shipped_at': order.shipped_at.isoformat() if order.shipped_at else None,
            'delivered_at': order.delivered_at.isoformat() if order.delivered_at else None,
        })
    
    return redirect('order_detail', order_id=order.id)