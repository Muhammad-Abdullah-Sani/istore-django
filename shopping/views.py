from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from catalog.models import Product
from .models import CartItem, Wishlist


def _back(request, fallback='catalog:dashboard'):
    """Pichle page par wapas jao, lekin sirf agar wo apni hi site ka ho."""
    url = request.META.get('HTTP_REFERER', '')
    if url and url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(url)
    return redirect(fallback)


@login_required
def cart(request):
    items = CartItem.objects.filter(user=request.user).select_related('product')
    total = sum(i.subtotal for i in items)
    return render(request, 'shopping/cart.html', {'items': items, 'total': total})


@login_required
@require_POST
def add_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.status != 'available' or product.stock < 1:
        messages.error(request, 'This product is currently unavailable.')
    else:
        item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        if not created:
            item.quantity = min(item.quantity + 1, product.stock)
            item.save()
        messages.success(request, 'Product added to cart.')
    return _back(request)


@login_required
@require_POST
def update_cart(request, pk):
    item = get_object_or_404(CartItem, pk=pk, user=request.user)
    try:
        quantity = int(request.POST.get('quantity', ''))
    except (TypeError, ValueError):
        messages.error(request, 'Enter a valid quantity.')
        return redirect('shopping:cart')
    if quantity <= 0:
        item.delete()
    elif quantity > item.product.stock:
        messages.error(request, 'Requested quantity is not available in stock.')
    else:
        item.quantity = quantity
        item.save()
    return redirect('shopping:cart')


@login_required
@require_POST
def remove_cart(request, pk):
    CartItem.objects.filter(pk=pk, user=request.user).delete()
    return redirect('shopping:cart')


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'shopping/wishlist.html', {'items': items})


@login_required
@require_POST
def add_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    item, _ = Wishlist.objects.get_or_create(user=request.user, product=product)
    # Sirf wohi fields badlo jo form me aaye, warna purani details khali ho jati hain
    for field, limit in (('description', 1000), ('reason', 255), ('notes', 1000)):
        if field in request.POST:
            setattr(item, field, request.POST[field].strip()[:limit])
    if request.POST.get('priority') in ('Low', 'Medium', 'High'):
        item.priority = request.POST['priority']
    item.save()
    messages.success(request, 'Product saved to favourites.')
    return redirect('shopping:wishlist')


@login_required
@require_POST
def remove_wishlist(request, pk):
    Wishlist.objects.filter(pk=pk, user=request.user).delete()
    return redirect('shopping:wishlist')


@login_required
def add_favourite(request, pk):
    """Original 'add-favourite' page: pehle details lo (description, reason...), phir save karo."""
    product = get_object_or_404(Product, pk=pk)
    item = Wishlist.objects.filter(user=request.user, product=product).first()
    form = {
        'description': item.description if item else '',
        'reason': item.reason if item else '',
        'priority': item.priority if item else 'Medium',
        'notes': item.notes if item else '',
    }
    if request.method == 'POST':
        form = {k: request.POST.get(k, '').strip() for k in ('description', 'reason', 'notes')}
        form['priority'] = request.POST.get('priority', 'Medium')
        error = None
        if not form['description'] or len(form['description']) > 1000:
            error = 'Write a short description (maximum 1000 characters).'
        elif not form['reason'] or len(form['reason']) > 255:
            error = 'Tell us why you like this product (maximum 255 characters).'
        elif form['priority'] not in ('Low', 'Medium', 'High'):
            error = 'Choose a valid priority.'
        elif len(form['notes']) > 1000:
            error = 'Notes are too long (maximum 1000 characters).'
        if error:
            messages.error(request, error)
        else:
            Wishlist.objects.update_or_create(user=request.user, product=product, defaults=form)
            messages.success(request, 'Saved to your favourites.')
            return redirect('shopping:wishlist')
    return render(request, 'shopping/add_favourite.html', {'product': product, 'form': form})


@login_required
@require_POST
def favourite_remove(request, product_pk):
    """Category page ke card se (product id ke zariye) favourite hatao."""
    Wishlist.objects.filter(user=request.user, product_id=product_pk).delete()
    messages.success(request, 'Removed from your favourites.')
    return _back(request)