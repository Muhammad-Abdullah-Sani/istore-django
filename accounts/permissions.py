from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def is_store_admin(user):
    """True agar user superuser ho ya Profile.role == 'admin' ho."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.role == 'admin')


def store_admin_required(view):
    """Pehle login check, phir admin check. Admin na ho to dashboard par bhej do."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_store_admin(request.user):
            messages.error(request, 'Admin access required.')
            return redirect('catalog:dashboard')
        return view(request, *args, **kwargs)
    return login_required(wrapper)