from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import urlencode


def staff_required(view):
    """Only active staff users may open dashboard pages."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        user = request.user
        if user.is_authenticated and user.is_active and user.is_staff:
            return view(request, *args, **kwargs)
        if user.is_authenticated:
            messages.error(request, "This account doesn't have dashboard access.")
        login_url = reverse('dashboard:login')
        return redirect(f"{login_url}?{urlencode({'next': request.get_full_path()})}")

    return wrapper
