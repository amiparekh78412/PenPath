
from django.conf import settings
from django.db import models


class AuditLog(models.Model):

    class Action(models.TextChoices):
        LOGIN = "LOGIN", "User Login"
        LOGOUT = "LOGOUT", "User Logout"
        LOGIN_FAILED = "LOGIN_FAILED", "Failed Login"

        USER_CREATED = "USER_CREATED", "User Created"
        USER_UPDATED = "USER_UPDATED", "User Updated"
        USER_ACTIVATED = "USER_ACTIVATED", "User Activated"
        USER_DEACTIVATED = "USER_DEACTIVATED", "User Deactivated"
        USER_DELETED = "USER_DELETED", "User Deleted"
        ROLE_CHANGED = "ROLE_CHANGED", "Role Changed"

        ASSESSMENT_CREATED = "ASSESSMENT_CREATED", "Assessment Created"
        SCOPE_APPROVED = "SCOPE_APPROVED", "Scope Approved"
        REPORT_GENERATED = "REPORT_GENERATED", "Report Generated"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs"
    )

    action = models.CharField(
        max_length=50,
        choices=Action.choices
    )

    target_type = models.CharField(
        max_length=100,
        blank=True
    )

    target_id = models.CharField(
        max_length=100,
        blank=True
    )

    description = models.TextField()

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    metadata = models.JSONField(
        default=dict,
        blank=True
    )

    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):
        return f"{self.action} - {self.actor} - {self.timestamp}"
