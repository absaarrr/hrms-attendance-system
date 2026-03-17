from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.employees.models import Employee


class PerformanceReview(models.Model):
    PERIOD_CHOICES = [
        ('weekly',  'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly','Quarterly'),
        ('yearly',  'Yearly'),
        ('custom',  'Custom Range'),
    ]

    employee       = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='performance_reviews')
    reviewer       = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True,
                        related_name='given_reviews')
    period_type    = models.CharField(max_length=20, choices=PERIOD_CHOICES, default='monthly')
    period_start   = models.DateField()
    period_end     = models.DateField()

    # Computed metrics (filled on save/generate)
    total_tasks_completed = models.PositiveIntegerField(default=0)
    total_tasks_assigned  = models.PositiveIntegerField(default=0)
    total_hours_worked    = models.DecimalField(max_digits=8, decimal_places=1, default=0)
    attendance_days       = models.PositiveIntegerField(default=0)
    total_working_days    = models.PositiveIntegerField(default=0)

    # Computed scores
    task_completion_score = models.DecimalField(max_digits=5, decimal_places=1, default=0,
        help_text='% tasks completed')
    attendance_score      = models.DecimalField(max_digits=5, decimal_places=1, default=0,
        help_text='% attendance')
    efficiency_score      = models.DecimalField(max_digits=5, decimal_places=1, default=0,
        help_text='avg hours per task')

    # Supervisor input
    supervisor_rating     = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text='0–10 rating by supervisor'
    )
    overall_score         = models.DecimalField(max_digits=5, decimal_places=1, default=0,
        help_text='Weighted overall score 0–100')
    strengths             = models.TextField(blank=True)
    improvements          = models.TextField(blank=True)
    comments              = models.TextField(blank=True)

    is_published          = models.BooleanField(default=False,
        help_text='Published reviews are visible to the employee')
    created_at            = models.DateTimeField(auto_now_add=True)
    updated_at            = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-period_end', 'employee']
        verbose_name = 'Performance Review'
        verbose_name_plural = 'Performance Reviews'

    def __str__(self):
        return f"{self.employee.get_full_name()} — {self.period_start} to {self.period_end}"

    def compute_scores(self):
        """Pull live data from attendance and timesheets and compute scores."""
        from apps.attendance.models import Attendance
        from django.db.models import Sum, Count, Q

        # Attendance score
        att_qs = Attendance.objects.filter(
            employee=self.employee,
            date__range=[self.period_start, self.period_end]
        )
        self.attendance_days    = att_qs.filter(status__in=['present', 'approved']).count()
        self.total_working_days = att_qs.count() or 1
        self.attendance_score   = round((self.attendance_days / self.total_working_days) * 100, 1)

        # Timesheet / task data
        try:
            from apps.timesheets.models import DailyTaskUpdate
            ts_qs = DailyTaskUpdate.objects.filter(
                employee=self.employee,
                date__range=[self.period_start, self.period_end]
            )
            agg = ts_qs.aggregate(
                total_hours=Sum('hours_spent'),
                total_tasks=Count('id'),
                done=Count('id', filter=Q(status='completed'))
            )
            self.total_hours_worked      = agg['total_hours'] or 0
            self.total_tasks_assigned    = agg['total_tasks'] or 0
            self.total_tasks_completed   = agg['done'] or 0
            self.task_completion_score   = round(
                (self.total_tasks_completed / max(self.total_tasks_assigned, 1)) * 100, 1)
            hrs = float(self.total_hours_worked)
            tasks = max(self.total_tasks_assigned, 1)
            self.efficiency_score = round(min(hrs / tasks, 10) * 10, 1)
        except Exception:
            pass

        # Overall score: 40% task completion + 30% attendance + 30% supervisor rating
        rating_score = (self.supervisor_rating / 10) * 100
        self.overall_score = round(
            0.40 * float(self.task_completion_score) +
            0.30 * float(self.attendance_score) +
            0.30 * rating_score, 1
        )

    @property
    def overall_grade(self):
        s = float(self.overall_score)
        if s >= 90: return ('A+', '#16a34a')
        if s >= 80: return ('A',  '#22c55e')
        if s >= 70: return ('B',  '#2563eb')
        if s >= 60: return ('C',  '#f59e0b')
        if s >= 50: return ('D',  '#f97316')
        return ('F', '#dc2626')
