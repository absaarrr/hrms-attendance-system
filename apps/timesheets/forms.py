from django import forms
from .models import DailyTaskUpdate


class DailyTaskForm(forms.ModelForm):
    class Meta:
        model = DailyTaskUpdate
        fields = ['project_name', 'task_id', 'task_details',
                  'hours_spent', 'progress_pct', 'status', 'work_type']
        widgets = {
            'project_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. HRMS, CRM, Internal'
            }),
            'task_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. TKT-001 (optional)'
            }),
            'task_details': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe what you worked on...'
            }),
            'hours_spent': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.5',
                'min': '0.1',
                'max': '24',
                'placeholder': 'e.g. 2.5'
            }),
            'progress_pct': forms.NumberInput(attrs={
                'class': 'form-control',
                'type': 'range',
                'min': '0',
                'max': '100',
                'step': '5',
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'work_type': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'project_name': 'Project Name',
            'task_id':      'Task ID / Ticket',
            'task_details': 'Task Description',
            'hours_spent':  'Hours Spent',
            'progress_pct': 'Progress (%)',
            'status':       'Status',
            'work_type':    'Work Type',
        }


class TimesheetFilterForm(forms.Form):
    date_from   = forms.DateField(required=False, widget=forms.DateInput(
        attrs={'class': 'form-control', 'type': 'date'}))
    date_to     = forms.DateField(required=False, widget=forms.DateInput(
        attrs={'class': 'form-control', 'type': 'date'}))
    project     = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'Project name...'}))
    status      = forms.ChoiceField(required=False, choices=[('', 'All Statuses')] +
                                    DailyTaskUpdate.STATUS_CHOICES,
                                    widget=forms.Select(attrs={'class': 'form-select'}))
    employee_id = forms.IntegerField(required=False, widget=forms.HiddenInput())
