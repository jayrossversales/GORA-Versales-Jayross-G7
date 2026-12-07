from django import forms
from .models import Plan
from django.contrib.auth import get_user_model

User = get_user_model()

class PlanForm(forms.ModelForm):

    class Meta:
        model = Plan
        fields = [
            'title',
            'description',
            'activity_date',
            'activity_time',
            'location',
            'suggested_budget',
            'status',
        ]

        widgets = {
            'activity_date': forms.DateInput(attrs={
                'type': 'date'
            }),
            'activity_time': forms.TimeInput(attrs={
                'type': 'time'
            }),
            'description': forms.Textarea(attrs={
                'rows': 4
            }),
        }

    def clean_suggested_budget(self):
        budget = self.cleaned_data.get('suggested_budget')

        if budget is not None and budget < 0:
            raise forms.ValidationError(
                "Suggested budget cannot be negative."
            )

        return budget

class InvitationForm(forms.Form):

    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(role='member'),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label='Select members to invite'
    )
