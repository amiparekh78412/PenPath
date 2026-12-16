
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect

from accounts.permissions import admin_required
from auditlog.models import AuditLog
from auditlog.services import record_audit_event

from .forms import AssessmentCreationForm
from .models import Assessment


@login_required
def assessment_list(request):
    user = request.user

    # Determine user permissions
    is_admin = user.is_superuser or user.role == "ADMIN"
    is_tester = user.role == "TESTER"
    is_viewer = user.role == "VIEWER"

    # Assessment visibility
    if is_admin:
        assessments = Assessment.objects.all()

    elif is_tester or is_viewer:
        assessments = Assessment.objects.filter(
            assigned_to=user
        )

    else:
        assessments = Assessment.objects.none()

    assessments = assessments.select_related(
        "created_by",
        "assigned_to",
    ).order_by("-created_at")

    # Template context
    context = {
        "assessments": assessments,
        "is_admin": is_admin,
        "is_tester": is_tester,
        "is_viewer": is_viewer,
        "is_workspace": True,
    }

    return render(
        request,
        "assessments/assessment_list.html",
        context,
    )


@admin_required
def assessment_create(request):

    if request.method == "POST":
        form = AssessmentCreationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                assessment = form.save(commit=False)

                assessment.created_by = request.user
                assessment.status = Assessment.Status.DRAFT

                assessment.save()

                record_audit_event(
                    request=request,
                    action=AuditLog.Action.ASSESSMENT_CREATED,
                    description=(
                        f"Created assessment '{assessment.title}'."
                    ),
                    target=assessment,
                    metadata={
                        "assigned_to": (
                            assessment.assigned_to.username
                            if assessment.assigned_to
                            else None
                        ),
                        "status": assessment.status,
                    },
                )

            messages.success(
                request,
                f"Assessment '{assessment.title}' created successfully.",
            )

            return redirect("assessment_list")

    else:
        form = AssessmentCreationForm()

    return render(
        request,
        "assessments/assessment_form.html",
        {
            "form": form,
            "page_title": "Create Assessment",
            "is_workspace": True,
            "is_admin": True,
        },
    )
