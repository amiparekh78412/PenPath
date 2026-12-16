
def penpath_context(request):
    if not request.user.is_authenticated:
        return {
            "is_admin": False,
            "is_tester": False,
            "is_viewer": False,
            "is_workspace": False,
        }

    user = request.user

    is_admin = user.is_superuser or user.role == "ADMIN"
    is_tester = user.role == "TESTER"
    is_viewer = user.role == "VIEWER"

    current_url = getattr(request.resolver_match, "url_name", None)

    # Admin keeps the Admin Panel layout on profile management.
    # Testers and Viewers use the Workspace layout.
    is_workspace = (
        current_url == "workspace"
        or (
            current_url == "profile_management"
            and not is_admin
        )
    )

    return {
        "is_admin": is_admin,
        "is_tester": is_tester,
        "is_viewer": is_viewer,
        "is_workspace": is_workspace,
    }
