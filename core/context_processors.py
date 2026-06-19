from orders.models import Cart
from store.models import Wishlist, Category

def site_context(request):
    # Get all parent categories
    categories = Category.objects.filter(parent=None, is_active=True)
    
    # Get cart item count
    cart_item_count = 0
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart_item_count = cart.total_items
    else:
        # For anonymous users, use session
        session_key = request.session.session_key
        if session_key:
            cart = Cart.objects.filter(session_key=session_key).first()
            if cart:
                cart_item_count = cart.total_items
    
    # Get unread notification count
    unread_notification_count = 0
    if request.user.is_authenticated:
        from core.models import Notification
        unread_notification_count = Notification.objects.filter(
            user=request.user, 
            is_read=False
        ).count()
    
    return {
        'categories': categories,
        'cart_count': cart_item_count,
        'unread_notification_count': unread_notification_count,
    }
def wishlist_context(request):
    # Get wishlist item count
    wishlist_item_count = 0
    if request.user.is_authenticated:
        wishlist_item_count = request.user.wishlist.count()
    
    return {
        'wishlist_count': wishlist_item_count,
    }