
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator

from .models import User
from .forms import (
    PenPathUserCreationForm,
    PenPathUserUpdateForm,
    ProfileUpdateForm,
)
from .permissions import admin_required

from auditlog.models import AuditLog
from auditlog.services import record_audit_event


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@login_required
def dashboard(request):
    user = request.user

    is_admin = user.is_superuser or user.role == "ADMIN"

    # Redirect non-admin users to their workspace.
    if not is_admin:
        return redirect("workspace")

    context = {
        "total_assessments": 0,
        "approved_targets": 0,
        "total_findings": 0,
        "reports_generated": 0,

        "is_admin": True,
        "is_tester": False,
        "is_viewer": False,

        "can_manage_users": True,
        "can_manage_assessments": True,
        "can_manage_scope": True,
        "can_view_findings": True,
        "can_manage_findings": True,
        "can_view_reports": True,
        "can_generate_reports": True,
    }

    return render(request, "dashboard.html", context)


# ============================================================
# USER MANAGEMENT
# ADMIN ONLY
# ============================================================

@admin_required
def user_management(request):

    # Create user
    if request.method == "POST":
        form = PenPathUserCreationForm(request.POST)

        if form.is_valid():
            new_user = form.save()

            record_audit_event(
                request=request,
                action=AuditLog.Action.USER_CREATED,
                description=f"Created user '{new_user.username}'.",
                target=new_user,
                metadata={
                    "role": new_user.role,
                },
            )

            messages.success(
                request,
                f"User '{new_user.username}' was created successfully."
            )

            return redirect("user_management")

    else:
        form = PenPathUserCreationForm()

    # All users
    all_users = User.objects.all().order_by("-date_joined")

    # Account statistics
    total_users = all_users.count()
    active_users = all_users.filter(is_active=True).count()
    inactive_users = all_users.filter(is_active=False).count()
    total_admins = all_users.filter(role="ADMIN").count()
    total_testers = all_users.filter(role="TESTER").count()
    total_viewers = all_users.filter(role="VIEWER").count()

    # Search
    search_query = request.GET.get("q", "").strip()

    if search_query:
        all_users = all_users.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
        )

    # Role filter
    selected_role = request.GET.get("role", "")

    valid_roles = [choice[0] for choice in User.Role.choices]

    if selected_role in valid_roles:
        all_users = all_users.filter(role=selected_role)
    else:
        selected_role = ""

    # Status filter
    selected_status = request.GET.get("status", "")

    if selected_status == "active":
        all_users = all_users.filter(is_active=True)

    elif selected_status == "inactive":
        all_users = all_users.filter(is_active=False)

    else:
        selected_status = ""

    # Pagination
    paginator = Paginator(all_users, 10)

    page_number = request.GET.get("page")
    users_page = paginator.get_page(page_number)

    context = {
        "form": form,
        "users": users_page,
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users,
        "total_admins": total_admins,
        "total_testers": total_testers,
        "total_viewers": total_viewers,
        "search_query": search_query,
        "selected_role": selected_role,
        "selected_status": selected_status,
        "role_choices": User.Role.choices,
    }

    return render(
        request,
        "accounts/user_management.html",
        context
    )


# ============================================================
# EDIT USER
# ADMIN ONLY
# ============================================================

@admin_required
def edit_user(request, user_id):

    account = get_object_or_404(User, id=user_id)

    # Protect administrative accounts
    if account.is_superuser or account.role == "ADMIN":
        messages.error(
            request,
            "Administrative accounts are protected."
        )
        return redirect("user_management")

    if request.method == "POST":
        old_role = account.role

        form = PenPathUserUpdateForm(
            request.POST,
            instance=account
        )

        if form.is_valid():
            updated_user = form.save()

            # Record general user update
            record_audit_event(
                request=request,
                action=AuditLog.Action.USER_UPDATED,
                description=f"Updated user '{updated_user.username}'.",
                target=updated_user,
                metadata={
                    "role": updated_user.role,
                },
            )

            # Record role change separately
            if old_role != updated_user.role:
                record_audit_event(
                    request=request,
                    action=AuditLog.Action.ROLE_CHANGED,
                    description=(
                        f"Changed role for '{updated_user.username}'."
                    ),
                    target=updated_user,
                    metadata={
                        "old_role": old_role,
                        "new_role": updated_user.role,
                    },
                )

            messages.success(
                request,
                "User updated successfully."
            )

            return redirect("user_management")

    else:
        form = PenPathUserUpdateForm(instance=account)

    return render(
        request,
        "accounts/edit_user.html",
        {
            "form": form,
            "account": account,
        }
    )


# ============================================================
# ACTIVATE / DEACTIVATE USER
# ADMIN ONLY
# ============================================================

@admin_required
@require_POST
def toggle_user_status(request, user_id):

    account = get_object_or_404(User, id=user_id)

    # Protect administrative accounts
    if account.is_superuser or account.role == "ADMIN":
        messages.error(
            request,
            "Administrative accounts are protected."
        )
        return redirect("user_management")

    account.is_active = not account.is_active

    account.save(update_fields=["is_active"])

    status = "activated" if account.is_active else "deactivated"

    action = (
        AuditLog.Action.USER_ACTIVATED
        if account.is_active
        else AuditLog.Action.USER_DEACTIVATED
    )

    record_audit_event(
        request=request,
        action=action,
        description=f"User '{account.username}' was {status}.",
        target=account,
        metadata={
            "is_active": account.is_active,
        },
    )

    messages.success(
        request,
        f"User '{account.username}' was {status} successfully."
    )

    return redirect("user_management")


# ============================================================
# DELETE USER
# ADMIN ONLY
# ============================================================

@admin_required
@require_POST
def delete_user(request, user_id):

    account = get_object_or_404(User, id=user_id)

    # Protect administrative accounts
    if account.is_superuser or account.role == "ADMIN":
        messages.error(
            request,
            "Administrative accounts are protected."
        )
        return redirect("user_management")

    username = account.username
    role = account.role

    # Record deletion before deleting the account
    record_audit_event(
        request=request,
        action=AuditLog.Action.USER_DELETED,
        description=f"Deleted user '{username}'.",
        target=account,
        metadata={
            "username": username,
            "role": role,
        },
    )

    account.delete()

    messages.success(
        request,
        f"User '{username}' was deleted successfully."
    )

    return redirect("user_management")


# ============================================================
# PROFILE MANAGEMENT
# ALL AUTHENTICATED USERS
# ============================================================

@login_required
def profile_management(request):

    user = request.user

    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            instance=user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your profile was updated successfully."
            )

            return redirect("profile_management")

    else:
        form = ProfileUpdateForm(instance=user)

    context = {
        "form": form,
        "profile_user": user,
    }

    return render(
        request,
        "accounts/profile_management.html",
        context
    )


# ============================================================
# TESTER / VIEWER WORKSPACE
# ALL AUTHENTICATED USERS
# ============================================================

@login_required
def workspace(request):

    user = request.user

    is_admin = user.is_superuser or user.role == "ADMIN"
    is_tester = user.role == "TESTER"
    is_viewer = user.role == "VIEWER"

    context = {
        "is_admin": is_admin,
        "is_tester": is_tester,
        "is_viewer": is_viewer,

        # User management
        "can_manage_users": is_admin,

        # Assessment permissions
        "can_manage_assessments": is_admin or is_tester,
        "can_manage_scope": is_admin or is_tester,

        # Findings and reports
        "can_view_findings": True,
        "can_manage_findings": is_admin or is_tester,
        "can_view_reports": True,
        "can_generate_reports": is_admin or is_tester,
    }

    return render(
        request,
        "workspace.html",
        context
    )
