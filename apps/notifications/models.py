from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    TYPE_CHOICES = [
        ('task_assigned',     'Task Assigned'),
        ('task_created',      'Task Created'),
        ('employee_added',    'Employee Added'),
        ('department_added',  'Department Added'),
        ('leave_request',     'Leave Request'),
        ('leave_approved',    'Leave Approved'),
        ('leave_rejected',    'Leave Rejected'),
        ('attendance_request','Attendance Request'),
        ('attendance_approved','Attendance Approved'),
        ('payroll_generated', 'Payroll Generated'),
        ('review_created',    'Performance Review'),
        ('system_alert',      'System Alert'),
        ('general',           'General'),
    ]

    user            = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title           = models.CharField(max_length=200)
    message         = models.TextField()
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default='general')
    related_id      = models.PositiveIntegerField(null=True, blank=True,
                        help_text='PK of the related object')
    action_url      = models.CharField(max_length=300, blank=True,
                        help_text='URL for the action button')
    action_label    = models.CharField(max_length=50, blank=True, default='View')
    is_read         = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"[{self.user.username}] {self.title}"

    @property
    def type_icon(self):
        return {
            'task_assigned':      'bi-ticket-perforated',
            'task_created':       'bi-plus-circle',
            'employee_added':     'bi-person-plus',
            'department_added':   'bi-building-plus',
            'leave_request':      'bi-calendar-x',
            'leave_approved':     'bi-calendar-check',
            'leave_rejected':     'bi-calendar-x-fill',
            'attendance_request': 'bi-clock',
            'attendance_approved':'bi-clock-history',
            'payroll_generated':  'bi-cash-stack',
            'review_created':     'bi-star',
            'system_alert':       'bi-exclamation-triangle',
            'general':            'bi-bell',
        }.get(self.notification_type, 'bi-bell')

    @property
    def type_color(self):
        return {
            'task_assigned':      '#7c3aed',
            'leave_request':      '#f59e0b',
            'leave_approved':     '#16a34a',
            'leave_rejected':     '#dc2626',
            'attendance_request': '#2563eb',
            'attendance_approved':'#059669',
            'payroll_generated':  '#0891b2',
            'review_created':     '#d97706',
            'system_alert':       '#dc2626',
        }.get(self.notification_type, '#64748b')
