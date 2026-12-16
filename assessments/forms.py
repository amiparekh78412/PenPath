
from django import forms

from .models import Assessment
from accounts.models import User


class AssessmentCreationForm(forms.ModelForm):

    class Meta:
        model = Assessment

        fields = [
            "title",
            "description",
            "objectives",
            "assigned_to",
            "start_date",
            "end_date",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter assessment title",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Describe the security assessment",
            }),

            "objectives": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Enter assessment objectives",
            }),

            "assigned_to": forms.Select(attrs={
                "class": "form-select",
            }),

            "start_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),

            "end_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["assigned_to"].queryset = User.objects.filter(
            role="TESTER",
            is_active=True,
        ).order_by("username")

        self.fields["assigned_to"].required = False

        self.fields["assigned_to"].empty_label = "Select a Tester"

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date and end_date < start_date:
            self.add_error(
                "end_date",
                "End date cannot be earlier than start date."
            )

        return cleaned_data
