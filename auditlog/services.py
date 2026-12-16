
from .models import AuditLog


def record_audit_event(
    request,
    action,
    description,
    target=None,
    metadata=None,
):
    """
    Record an important action performed in PenPath.
    Safely handles requests without request.user.
    """

    actor = getattr(request, "user", None)

    if actor is not None and not actor.is_authenticated:
        actor = None

    target_type = ""
    target_id = ""

    if target is not None:
        target_type = target._meta.label
        target_id = str(target.pk)

    ip_address = request.META.get("REMOTE_ADDR")

    return AuditLog.objects.create(
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=target_id,
        description=description,
        ip_address=ip_address,
        metadata=metadata or {},
    )
