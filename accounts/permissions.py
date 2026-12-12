
from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*allowed_roles):
    """
    Allow access only to authenticated users with an allowed role.
    Superusers always have full access.
    """

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            user = request.user

            # Redirect unauthenticated users to login
            if not user.is_authenticated:
                return redirect("login")

            # Superusers have full access
            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Check the user's assigned role
            if user.role in allowed_roles:
                return view_func(request, *args, **kwargs)

            # Reject unauthorized access
            raise PermissionDenied

        return wrapper

    return decorator


# Admin-only access
admin_required = role_required("ADMIN")


# Admin and Tester access
admin_or_tester_required = role_required("ADMIN", "TESTER")


# All authenticated users can access read-only pages.
# Use @login_required on those views.
