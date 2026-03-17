from django import forms
from django.contrib.auth.models import User
from .models import Task, TaskComment, TaskType, Priority, Severity, TaskState


class TaskForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show active options
        self.fields['task_type'].queryset = TaskType.objects.filter(is_active=True)
        self.fields['priority'].queryset = Priority.objects.filter(is_active=True)
        self.fields['severity'].queryset = Severity.objects.filter(is_active=True)
        self.fields['state'].queryset = TaskState.objects.filter(is_active=True)
        self.fields['assigned_to'].queryset = User.objects.filter(
            is_active=True
        ).order_by('first_name', 'last_name')
        # Custom label for assigned_to
        self.fields['assigned_to'].label_from_instance = lambda u: (
            u.get_full_name() or u.username
        )
        # Make required fields explicit
        self.fields['title'].required = True
        self.fields['description'].required = True
        self.fields['task_type'].required = True
        self.fields['priority'].required = True
        self.fields['severity'].required = True
        self.fields['state'].required = True

    class Meta:
        model = Task
        fields = [
            'title', 'description', 'task_type', 'priority',
            'severity', 'state', 'assigned_to', 'due_date',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Brief summary of the task...',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Detailed description...',
            }),
            'task_type': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'state': forms.Select(attrs={'class': 'form-select'}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }


class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add a comment...',
            }),
        }
        labels = {'content': ''}


class TaskTypeForm(forms.ModelForm):
    class Meta:
        model = TaskType
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PriorityForm(forms.ModelForm):
    class Meta:
        model = Priority
        fields = ['name', 'description', 'level', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'level': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class SeverityForm(forms.ModelForm):
    class Meta:
        model = Severity
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TaskStateForm(forms.ModelForm):
    class Meta:
        model = TaskState
        fields = ['name', 'description', 'order', 'is_closed', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_closed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TaskFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search title or ticket #...',
        })
    )
    state = forms.ModelChoiceField(
        queryset=TaskState.objects.filter(is_active=True),
        required=False,
        empty_label='All States',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    priority = forms.ModelChoiceField(
        queryset=Priority.objects.filter(is_active=True),
        required=False,
        empty_label='All Priorities',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    task_type = forms.ModelChoiceField(
        queryset=TaskType.objects.filter(is_active=True),
        required=False,
        empty_label='All Types',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.filter(is_active=True),
        required=False,
        empty_label='All Assignees',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
