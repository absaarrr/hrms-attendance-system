from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.employees.models import Employee


class DailyTaskUpdate(models.Model):

    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed',   'Completed'),
        ('blocked',     'Blocked'),
    ]

    WORK_TYPE_CHOICES = [
        ('development',    'Development'),
        ('meeting',        'Meeting'),
        ('documentation',  'Documentation'),
        ('research',       'Research'),
        ('support',        'Support'),
        ('testing',        'Testing'),
        ('deployment',     'Deployment'),
        ('other',          'Other'),
    ]

    employee    = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='daily_tasks'
    )
    date        = models.DateField()

    # Task details
    project_name  = models.CharField(max_length=200)
    task_id       = models.CharField(max_length=100, blank=True,
                                     help_text='Optional ticket/task ID e.g. TKT-001')
    task_details  = models.TextField(help_text='What did you work on?')
    hours_spent   = models.DecimalField(
        max_digits=4, decimal_places=1,
        validators=[MinValueValidator(0.1), MaxValueValidator(24)],
        help_text='Hours spent on this task'
    )
    progress_pct  = models.PositiveIntegerField(
        default=0,
        validators=[MaxValueValidator(100)],
        verbose_name='Progress %',
        help_text='0–100'
    )
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    work_type     = models.CharField(max_length=20, choices=WORK_TYPE_CHOICES, default='development')

    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', 'employee']
        verbose_name = 'Daily Task Update'
        verbose_name_plural = 'Daily Task Updates'
        # Allow multiple tasks per employee per day — only unique by (employee, date, task_id) when task_id given
        indexes = [
            models.Index(fields=['employee', 'date']),
            models.Index(fields=['date']),
            models.Index(fields=['project_name']),
        ]

    def __str__(self):
        return f"{self.employee.get_full_name()} | {self.date} | {self.project_name}"

    @property
    def status_color(self):
        return {
            'not_started': '#94a3b8',
            'in_progress': '#2563eb',
            'completed':   '#16a34a',
            'blocked':     '#dc2626',
        }.get(self.status, '#94a3b8')

    @property
    def work_type_icon(self):
        return {
            'development':   'bi-code-slash',
            'meeting':       'bi-camera-video',
            'documentation': 'bi-file-text',
            'research':      'bi-search',
            'support':       'bi-headset',
            'testing':       'bi-bug',
            'deployment':    'bi-cloud-upload',
            'other':         'bi-three-dots',
        }.get(self.work_type, 'bi-briefcase')
