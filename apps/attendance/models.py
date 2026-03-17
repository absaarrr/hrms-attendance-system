from django.db import models
from apps.employees.models import Employee


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave'),
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('half_day', 'Half Day'),
    ]

    LEAVE_TYPE_CHOICES = [
        ('annual', 'Annual Leave'),
        ('sick', 'Sick Leave'),
        ('casual', 'Casual Leave'),
        ('unpaid', 'Unpaid Leave'),
        ('maternity', 'Maternity Leave'),
        ('paternity', 'Paternity Leave'),
        ('other', 'Other'),
    ]

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE,
        related_name='attendances'
    )
    date = models.DateField()
    login_time = models.TimeField(null=True, blank=True)
    logout_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    approved_by = models.ForeignKey(
        Employee, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_attendances'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, null=True)
    working_hours = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'date']
        ordering = ['-date']
        verbose_name = 'Attendance'
        verbose_name_plural = 'Attendances'

    def __str__(self):
        return f"{self.employee} - {self.date} ({self.status})"

    def calculate_working_hours(self):
        if self.login_time and self.logout_time:
            from datetime import datetime, date
            login_dt = datetime.combine(date.today(), self.login_time)
            logout_dt = datetime.combine(date.today(), self.logout_time)
            diff = logout_dt - login_dt
            hours = diff.total_seconds() / 3600
            return round(hours, 2)
        return None

    def save(self, *args, **kwargs):
        self.working_hours = self.calculate_working_hours()
        super().save(*args, **kwargs)
