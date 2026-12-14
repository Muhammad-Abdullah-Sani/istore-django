from django.db.models import Sum
from accounts.permissions import is_store_admin
from shopping.models import CartItem
PAGE_NAMES = {
    'dashboard': 'dashboard',
    'login': 'login',
    'signup': 'signup',
    'profile': 'profile',
    'checkout': 'checkout',
    'admin': 'admin',
    'wishlist': 'favourites',
    'add_favourite': 'add-favourite',
    'products': 'product',
    'order_detail': 'checkout',
    'my_orders': 'checkout',
    'cart': 'checkout',
}


def site_context(request):
    count = 0
    if request.user.is_authenticated:
        count = CartItem.objects.filter(user=request.user).aggregate(n=Sum('quantity'))['n'] or 0
    match = request.resolver_match
    page = PAGE_NAMES.get(match.url_name, match.url_name) if match else ''
    category = match.kwargs.get('category', '') if match else ''
    return {
        'cart_count': count,
        'is_store_admin': is_store_admin(request.user),
        'page_name': page,  
        'page_category': category, 
    }