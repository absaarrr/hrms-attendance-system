from django import forms
from .models import PayrollRecord, MONTH_CHOICES
from datetime import date


class PayrollRecordForm(forms.ModelForm):
    class Meta:
        model  = PayrollRecord
        fields = [
            'employee', 'month', 'year',
            'basic_salary', 'hra', 'transport_allowance', 'other_allowances', 'bonus',
            'pf_deduction', 'tax_deduction', 'other_deductions',
            'days_worked', 'notes', 'status', 'paid_on',
        ]
        widgets = {
            'employee':           forms.Select(attrs={'class': 'form-select'}),
            'month':              forms.Select(attrs={'class': 'form-select'}),
            'year':               forms.NumberInput(attrs={'class': 'form-control', 'min': 2020}),
            'basic_salary':       forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'hra':                forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'transport_allowance':forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_allowances':   forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'bonus':              forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'pf_deduction':       forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_deduction':      forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_deductions':   forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'days_worked':        forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'notes':              forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'status':             forms.Select(attrs={'class': 'form-select'}),
            'paid_on':            forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class PayrollFilterForm(forms.Form):
    month = forms.ChoiceField(
        choices=[('', 'All Months')] + list(MONTH_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    year = forms.IntegerField(
        required=False,
        initial=date.today().year,
        widget=forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 2020})
    )
