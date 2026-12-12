
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Count
from django.core.paginator import Paginator

from .models import User
from .forms import PenPathUserCreationForm, PenPathUserUpdateForm
from .permissions import admin_required


@login_required
def dashboard(request):
    user = request.user

    is_admin = user.is_superuser or user.role == "ADMIN"
    is_tester = user.role == "TESTER"
    is_viewer = user.role == "VIEWER"

    context = {
        # Dashboard statistics
        "total_assessments": 0,
        "approved_targets": 0,
        "total_findings": 0,
        "reports_generated": 0,

        # Role information
        "is_admin": is_admin,
        "is_tester": is_tester,
        "is_viewer": is_viewer,

        # Feature access
        "can_manage_users": is_admin,
        "can_manage_assessments": is_admin or is_tester,
        "can_manage_scope": is_admin or is_tester,
        "can_view_findings": True,
        "can_manage_findings": is_admin or is_tester,
        "can_view_reports": True,
        "can_generate_reports": is_admin or is_tester,
    }

    return render(request, "dashboard.html", context)



@admin_required
def user_management(request):

    # Create user
    if request.method == "POST":
        form = PenPathUserCreationForm(request.POST)

        if form.is_valid():
            new_user = form.save()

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

    # Pagination: 10 users per page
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



def get_managed_user(user_id):
    account = get_object_or_404(User, id=user_id)

    # Protect all Admin and superuser accounts
    if account.is_superuser or account.role == "ADMIN":
        messages.error(
            None,
            "Administrative accounts are protected."
        )
        return None

    return account


@admin_required
def edit_user(request, user_id):
    account = get_object_or_404(User, id=user_id)

    if account.is_superuser or account.role == "ADMIN":
        messages.error(request, "Administrative accounts are protected.")
        return redirect("user_management")

    if request.method == "POST":
        form = PenPathUserUpdateForm(request.POST, instance=account)

        if form.is_valid():
            form.save()
            messages.success(request, "User updated successfully.")
            return redirect("user_management")
    else:
        form = PenPathUserUpdateForm(instance=account)

    return render(request, "accounts/edit_user.html", {
        "form": form,
        "account": account,
    })


@admin_required
@require_POST
def toggle_user_status(request, user_id):
    account = get_object_or_404(User, id=user_id)

    if account.is_superuser or account.role == "ADMIN":
        messages.error(request, "Administrative accounts are protected.")
        return redirect("user_management")

    account.is_active = not account.is_active
    account.save(update_fields=["is_active"])

    status = "activated" if account.is_active else "deactivated"

    messages.success(
        request,
        f"User '{account.username}' was {status} successfully."
    )

    return redirect("user_management")


@admin_required
@require_POST
def delete_user(request, user_id):
    account = get_object_or_404(User, id=user_id)

    if account.is_superuser or account.role == "ADMIN":
        messages.error(request, "Administrative accounts are protected.")
        return redirect("user_management")

    username = account.username
    account.delete()

    messages.success(
        request,
        f"User '{username}' was deleted successfully."
    )

    return redirect("user_management")


@login_required
def workspace(request):
    return render(request, "workspace.html")
