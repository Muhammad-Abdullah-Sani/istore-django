import re
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from accounts.permissions import store_admin_required
from catalog.models import Product
from shopping.models import CartItem
from .models import Order, OrderItem

MAX_QTY = 10


def validate_checkout(data, payment):
    """Pehli galti ka message wapas karta hai, sab theek ho to None."""
    if not data['full_name'] or len(data['full_name']) > 100:
        return 'Enter your full name (maximum 100 characters).'
    if not re.fullmatch(r'[0-9+\- ]{10,20}', data['phone']):
        return 'Enter a valid phone number, for example 0300-1234567.'
    if not 10 <= len(data['address']) <= 255:
        return 'Enter your full address (at least 10 characters).'
    if not 2 <= len(data['city']) <= 80:
        return 'Enter your city.'
    if len(re.sub(r'\D', '', data['cnic'])) != 13:
        return 'Enter a valid 13-digit CNIC, for example 12345-1234567-1.'
    if payment not in dict(Order.PAYMENTS):
        return 'Choose a payment method.'
    if not re.fullmatch(r'[A-Za-z0-9\-]{6,60}', data['transaction_id']):
        return 'Transaction ID must be 6 to 60 letters or numbers (no spaces).'
    return None


def payment_options():
    """settings.PAYMENT_METHODS ko template ke liye list bana do."""
    return [dict(info, key=key) for key, info in settings.PAYMENT_METHODS.items()]


@login_required
def checkout(request):
    product_id = request.GET.get('product', '')
    direct = None
    max_qty = MAX_QTY
    if product_id:
        if not product_id.isdigit():
            raise Http404
        direct = get_object_or_404(Product, pk=int(product_id))
        if direct.status != 'available' or direct.stock <= 0:
            messages.error(request, 'Sorry, this product is not available right now.')
            return redirect('catalog:products', category=direct.category)
        max_qty = min(direct.stock, MAX_QTY)
        lines = [(direct, 1)]
    else:
        lines = [(i.product, i.quantity) for i in CartItem.objects.filter(user=request.user).select_related('product')]
        if not lines:
            messages.info(request, 'Your cart is empty.')
            return redirect('shopping:cart')

    form = {'full_name': request.user.first_name, 'phone': '', 'address': '', 'city': '', 'cnic': '',
            'payment_method': '', 'transaction_id': '', 'quantity': '1'}

    if request.method == 'POST':
        for key in form:
            form[key] = request.POST.get(key, '').strip()
        error = None
        if direct:
            try:
                quantity = int(form['quantity'])
            except ValueError:
                quantity = 0
            if not 1 <= quantity <= MAX_QTY:
                error = 'Choose a quantity between 1 and 10.'
            elif quantity > direct.stock:
                error = f'Only {direct.stock} in stock. Please lower the quantity.'
            else:
                lines = [(direct, quantity)]
        if not error:
            error = validate_checkout(form, form['payment_method'])
        if error:
            messages.error(request, error)   # form ko wahi data ke saath dobara dikhao
        else:
            with transaction.atomic():
                # Rows lock karo taake do log ek hi waqt me aakhri piece na kharid lein
                locked = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=[p.pk for p, _ in lines])}
                for p, q in lines:
                    current = locked.get(p.pk)
                    if current is None or current.status != 'available' or current.stock < q:
                        messages.error(request, 'Sorry, there is not enough stock for this order. Please review it.')
                        return redirect('shopping:cart' if not direct else request.get_full_path())
                order_total = sum(locked[p.pk].price * q for p, q in lines)
                order = Order.objects.create(
                    user=request.user, total=order_total, full_name=form['full_name'], phone=form['phone'],
                    address=form['address'], city=form['city'], cnic=re.sub(r'\D', '', form['cnic']),
                    payment_method=form['payment_method'], transaction_id=form['transaction_id'])
                for p, q in lines:
                    current = locked[p.pk]
                    OrderItem.objects.create(order=order, product=current, quantity=q, price=current.price)
                    current.stock -= q
                    current.save(update_fields=['stock'])
                if not direct:
                    CartItem.objects.filter(user=request.user).delete()
            messages.success(request, 'Order placed successfully!')
            return redirect('sales:order_detail', pk=order.pk)

    unit_total = sum(p.price * q for p, q in lines)
    return render(request, 'sales/checkout.html', {
        'lines': [{'product': p, 'quantity': q, 'subtotal': p.price * q} for p, q in lines],
        'direct': direct, 'max_qty': max_qty, 'form': form,
        'total': unit_total, 'unit_price': direct.price if direct else 0,
        'payment_options': payment_options(),
    })


@login_required
def my_orders(request):
    return render(request, 'sales/orders.html', {'orders': Order.objects.filter(user=request.user).order_by('-created_at')})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), pk=pk, user=request.user)
    return render(request, 'sales/order_detail.html', {'order': order})


@store_admin_required
@require_POST
def admin_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    status = request.POST.get('status')
    if status in dict(Order.STATUSES):
        order.status = status
        order.save(update_fields=['status'])
        messages.success(request, 'Order status updated.')
    return redirect('catalog:admin')