from django import forms
from .models import LeaveType, LeaveAllocation, LeaveRequest


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model  = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'leave_type':  forms.Select(attrs={'class': 'form-select'}),
            'start_date':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date':    forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                  'placeholder': 'Reason (optional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['leave_type'].queryset = LeaveType.objects.filter(is_active=True)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_date')
        end   = cleaned.get('end_date')
        if start and end and end < start:
            raise forms.ValidationError('End date cannot be before start date.')
        return cleaned


class LeaveTypeForm(forms.ModelForm):
    class Meta:
        model  = LeaveType
        fields = ['name', 'description', 'default_days', 'is_paid', 'is_active', 'color']
        widgets = {
            'name':         forms.TextInput(attrs={'class': 'form-control'}),
            'description':  forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'default_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'is_paid':      forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active':    forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'color':        forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }


class LeaveAllocationForm(forms.ModelForm):
    class Meta:
        model  = LeaveAllocation
        fields = ['employee', 'leave_type', 'year', 'allocated_days', 'notes']
        widgets = {
            'employee':      forms.Select(attrs={'class': 'form-select'}),
            'leave_type':    forms.Select(attrs={'class': 'form-select'}),
            'year':          forms.NumberInput(attrs={'class': 'form-control', 'min': 2020}),
            'allocated_days':forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': 0}),
            'notes':         forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class BulkAllocationForm(forms.Form):
    leave_type     = forms.ModelChoiceField(
        queryset=LeaveType.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    year           = forms.IntegerField(
        min_value=2020,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    allocated_days = forms.DecimalField(
        max_digits=5, decimal_places=1, min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
    )


class LeaveReviewForm(forms.Form):
    action      = forms.ChoiceField(choices=[('approved', 'Approve'), ('rejected', 'Reject')],
                                     widget=forms.RadioSelect)
    review_note = forms.CharField(required=False, widget=forms.Textarea(
        attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional note'}))
