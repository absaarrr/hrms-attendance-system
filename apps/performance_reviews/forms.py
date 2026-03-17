from django import forms
from datetime import date, timedelta
from apps.employees.models import Employee
from .models import PerformanceReview


class ReviewCreateForm(forms.ModelForm):
    class Meta:
        model  = PerformanceReview
        fields = ['employee', 'period_type', 'period_start', 'period_end',
                  'supervisor_rating', 'strengths', 'improvements', 'comments', 'is_published']
        widgets = {
            'employee':         forms.Select(attrs={'class': 'form-select'}),
            'period_type':      forms.Select(attrs={'class': 'form-select'}),
            'period_start':     forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'period_end':       forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'supervisor_rating':forms.NumberInput(attrs={'class': 'form-control',
                                                          'type': 'range', 'min': 0, 'max': 10, 'step': 1}),
            'strengths':        forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                       'placeholder': 'Key strengths…'}),
            'improvements':     forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                       'placeholder': 'Areas for improvement…'}),
            'comments':         forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                       'placeholder': 'General comments…'}),
            'is_published':     forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, reviewer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if reviewer:
            role = getattr(getattr(reviewer, 'user', None), 'profile', None)
            if role and getattr(role, 'role', '') == 'supervisor':
                self.fields['employee'].queryset = Employee.objects.filter(
                    supervisor=reviewer, is_active=True)
            else:
                self.fields['employee'].queryset = Employee.objects.filter(is_active=True)

    def clean(self):
        cd = super().clean()
        start = cd.get('period_start')
        end   = cd.get('period_end')
        if start and end and end < start:
            raise forms.ValidationError('End date must be after start date.')
        return cd


class ReviewFilterForm(forms.Form):
    employee    = forms.ModelChoiceField(
        queryset=Employee.objects.filter(is_active=True),
        required=False,
        empty_label='All Employees',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    period_type = forms.ChoiceField(
        choices=[('', 'All Periods')] + PerformanceReview.PERIOD_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
