
from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
    user_login_failed,
)
from django.dispatch import receiver

from .models import AuditLog
from .services import record_audit_event


@receiver(user_logged_in, dispatch_uid="penpath_user_logged_in")
def log_user_login(sender, request, user, **kwargs):

    record_audit_event(
        request=request,
        action=AuditLog.Action.LOGIN,
        description=f"User '{user.username}' logged in successfully.",
        target=user,
        metadata={
            "username": user.username,
            "role": user.role,
        },
    )


@receiver(user_logged_out, dispatch_uid="penpath_user_logged_out")
def log_user_logout(sender, request, user, **kwargs):

    if user is None:
        return

    record_audit_event(
        request=request,
        action=AuditLog.Action.LOGOUT,
        description=f"User '{user.username}' logged out.",
        target=user,
        metadata={
            "username": user.username,
            "role": user.role,
        },
    )


@receiver(user_login_failed, dispatch_uid="penpath_user_login_failed")
def log_failed_login(sender, credentials, request, **kwargs):

    if request is None:
        return

    # Record the attempted username only.
    # Never store the submitted password.
    attempted_username = (
        credentials.get("username")
        or credentials.get("email")
        or "Unknown"
    )

    record_audit_event(
        request=request,
        action=AuditLog.Action.LOGIN_FAILED,
        description=f"Failed login attempt for '{attempted_username}'.",
        metadata={
            "attempted_username": str(attempted_username)[:150],
        },
    )
