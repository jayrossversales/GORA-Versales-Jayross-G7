from django import forms
from django.contrib.auth import get_user_model
from .models import Plan, Suggestion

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

class SuggestionForm(forms.ModelForm):

    class Meta:
        model = Suggestion
        fields = ['title', 'description']

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g. Beach outing'
            }),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Add some details about your suggestion...'
            }),
        }

class VoteForm(forms.Form):

    suggestion = forms.ModelChoiceField(
        queryset=Suggestion.objects.none(),
        widget=forms.RadioSelect,
        empty_label=None,
        label='Choose your preferred suggestion'
    )

    def __init__(self, *args, plan=None, **kwargs):
        super().__init__(*args, **kwargs)

        if plan is not None:
            self.fields['suggestion'].queryset = (
                Suggestion.objects.filter(plan=plan)
            )
            self.fields['suggestion'].label_from_instance = lambda suggestion: suggestion.title