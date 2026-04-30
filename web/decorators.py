"""View decorators for the frontend layer."""
from functools import wraps
from django.shortcuts import redirect


def session_required(view_func):
    """Require a web session containing the backend-issued token."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("usuario") or not request.session.get("token"):
            return redirect("web:login")
        return view_func(request, *args, **kwargs)

    return wrapper
