from django import forms
from .models import Attendance


class AttendanceMarkForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['date', 'login_time', 'logout_time', 'status', 'leave_type', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'login_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'logout_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show leave-relevant statuses for employee
        self.fields['status'].choices = [
            ('present', 'Present'),
            ('leave', 'Leave'),
            ('absent', 'Absent'),
        ]


class AttendanceApprovalForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['status', 'rejection_reason']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'rejection_reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Reason for rejection (if applicable)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            ('approved', 'Approve'),
            ('rejected', 'Reject'),
        ]
        self.fields['rejection_reason'].required = False
