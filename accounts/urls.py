
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path(
        "workspace/",
        views.workspace,
        name="workspace"
    ),

    path(
        "user-management/",
        views.user_management,
        name="user_management"
    ),

    path(
        "user-management/<int:user_id>/edit/",
        views.edit_user,
        name="edit_user"
    ),

    path(
        "user-management/<int:user_id>/toggle-status/",
        views.toggle_user_status,
        name="toggle_user_status"
    ),
    
    path(
        "user-management/<int:user_id>/delete/",
        views.delete_user,
        name="delete_user"
    ),

    path(
        "profile/",
        views.profile_management,
        name="profile_management"
    ),
]
