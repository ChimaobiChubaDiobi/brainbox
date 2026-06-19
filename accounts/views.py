import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import UserAddress
from orders.models import Order
from logistics.models import DeliveryZone

@login_required
def overview(request):
    user_orders = request.user.orders.all()
    orders_count = user_orders.count()
    pending_orders = user_orders.filter(status__in=['PENDING_PAYMENT', 'PROCESSING']).count()
    wishlist_count = request.user.wishlist.count() if hasattr(request.user, 'wishlist') else 0
    recent_orders = user_orders.order_by('-created_at')[:5]
    default_address = request.user.addresses.filter(is_default=True).first()
    
    context = {
        'orders_count': orders_count,
        'pending_orders': pending_orders,
        'wishlist_count': wishlist_count,
        'recent_orders': recent_orders,
        'default_address': default_address,
    }
    return render(request, 'accounts/overview.html', context)

@login_required
def inbox(request):
    return render(request, 'accounts/inbox.html')

@login_required
def reviews(request):
    return render(request, 'accounts/reviews.html')

@login_required
def followed_sellers(request):
    return render(request, 'accounts/followed_sellers.html')

@login_required
def recently_viewed(request):
    return render(request, 'accounts/recently_viewed.html')

@login_required
def settings(request):
    return render(request, 'accounts/settings.html')

@login_required
def address_book(request):
    addresses = request.user.addresses.all()
    context = {
        'addresses': addresses,
    }
    return render(request, 'accounts/address_book.html', context)

@login_required
def newsletter(request):
    return render(request, 'accounts/newsletter.html')


@login_required
def add_address_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            UserAddress.objects.create(
                user=request.user,
                address_type=data.get('address_type', 'HOME').upper(),
                full_name=data.get('full_name'),
                phone_number=data.get('phone_number'),
                state=data.get('state'),
                city=data.get('city'),
                zone=data.get('zone'),
                street_address=data.get('street_address'),
                is_default=data.get('is_default', False)
            )
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid request'})

@login_required
def get_address_api(request, address_id):
    try:
        address = get_object_or_404(UserAddress, id=address_id, user=request.user)
        return JsonResponse({
            'success': True,
            'address': {
                'id': address.id,
                'full_name': address.full_name,
                'phone_number': address.phone_number,
                'state': address.state,
                'city': address.city,
                'zone': address.zone,
                'street_address': address.street_address,
                'address_type': address.address_type.lower(),
                'is_default': address.is_default
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def update_address_api(request, address_id):
    if request.method == 'POST':
        try:
            address = get_object_or_404(UserAddress, id=address_id, user=request.user)
            data = json.loads(request.body)
            
            address.address_type = data.get('address_type', 'HOME').upper()
            address.full_name = data.get('full_name')
            address.phone_number = data.get('phone_number')
            address.state = data.get('state')
            address.city = data.get('city')
            address.zone = data.get('zone')
            address.street_address = data.get('street_address')
            address.is_default = data.get('is_default', False)
            address.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid request'})

@login_required
def set_default_address_api(request, address_id):
    if request.method == 'POST':
        try:
            address = get_object_or_404(UserAddress, id=address_id, user=request.user)
            address.is_default = True
            address.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid request'})

@login_required
def delete_address_api(request, address_id):
    if request.method == 'POST':
        try:
            address = get_object_or_404(UserAddress, id=address_id, user=request.user)
            address.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid request'})
