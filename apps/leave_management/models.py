from django.db import models
from django.core.validators import MinValueValidator
from apps.employees.models import Employee


class LeaveType(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    default_days = models.PositiveIntegerField(default=0,
        help_text='Default days allocated per year to all employees')
    is_paid     = models.BooleanField(default=True)
    is_active   = models.BooleanField(default=True)
    color       = models.CharField(max_length=20, default='#2563eb')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Leave Type'
        verbose_name_plural = 'Leave Types'


class LeaveAllocation(models.Model):
    """How many days of a specific leave type an employee is allocated."""
    employee    = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_allocations')
    leave_type  = models.ForeignKey(LeaveType, on_delete=models.CASCADE, related_name='allocations')
    year        = models.PositiveIntegerField(help_text='Calendar year e.g. 2026')
    allocated_days = models.DecimalField(max_digits=5, decimal_places=1,
        validators=[MinValueValidator(0)])
    notes       = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'leave_type', 'year']
        ordering = ['-year', 'employee']
        verbose_name = 'Leave Allocation'
        verbose_name_plural = 'Leave Allocations'

    def __str__(self):
        return f"{self.employee.get_full_name()} – {self.leave_type} ({self.year}): {self.allocated_days}d"

    @property
    def used_days(self):
        from django.db.models import Sum
        result = LeaveRequest.objects.filter(
            employee=self.employee,
            leave_type=self.leave_type,
            status='approved',
            start_date__year=self.year
        ).aggregate(total=Sum('total_days'))['total']
        return result or 0

    @property
    def remaining_days(self):
        return self.allocated_days - self.used_days


class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ('pending',  'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled','Cancelled'),
    ]

    employee    = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type  = models.ForeignKey(LeaveType, on_delete=models.CASCADE, related_name='requests')
    start_date  = models.DateField()
    end_date    = models.DateField()
    total_days  = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    reason      = models.TextField(blank=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    reviewed_by = models.ForeignKey(Employee, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='reviewed_leaves')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Leave Request'
        verbose_name_plural = 'Leave Requests'

    def __str__(self):
        return f"{self.employee.get_full_name()} – {self.leave_type} ({self.start_date} to {self.end_date})"

    def save(self, *args, **kwargs):
        if self.start_date and self.end_date:
            delta = (self.end_date - self.start_date).days + 1
            self.total_days = max(delta, 0)
        super().save(*args, **kwargs)

    @property
    def status_color(self):
        return {
            'pending':   '#f59e0b',
            'approved':  '#16a34a',
            'rejected':  '#dc2626',
            'cancelled': '#94a3b8',
        }.get(self.status, '#94a3b8')
