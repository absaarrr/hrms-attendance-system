from django.db import models
from django.core.validators import MinValueValidator
from apps.employees.models import Employee


MONTH_CHOICES = [
    (1,'January'),(2,'February'),(3,'March'),(4,'April'),
    (5,'May'),(6,'June'),(7,'July'),(8,'August'),
    (9,'September'),(10,'October'),(11,'November'),(12,'December'),
]


class PayrollRecord(models.Model):
    STATUS_CHOICES = [
        ('draft',     'Draft'),
        ('generated', 'Generated'),
        ('paid',      'Paid'),
    ]

    employee        = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='payroll_records')
    month           = models.PositiveSmallIntegerField(choices=MONTH_CHOICES)
    year            = models.PositiveIntegerField()

    # Earnings
    basic_salary    = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        validators=[MinValueValidator(0)])
    hra             = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        verbose_name='HRA', validators=[MinValueValidator(0)])
    transport_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        validators=[MinValueValidator(0)])
    other_allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        validators=[MinValueValidator(0)])
    bonus           = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        validators=[MinValueValidator(0)])

    # Deductions
    pf_deduction    = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        verbose_name='PF Deduction', validators=[MinValueValidator(0)])
    tax_deduction   = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        verbose_name='Tax (TDS)', validators=[MinValueValidator(0)])
    other_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0,
                        validators=[MinValueValidator(0)])

    # Computed
    gross_salary    = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_salary      = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Metadata
    days_worked     = models.PositiveIntegerField(default=0)
    notes           = models.TextField(blank=True)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    generated_by    = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True,
                        related_name='generated_payrolls')
    paid_on         = models.DateField(null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'month', 'year']
        ordering = ['-year', '-month', 'employee']
        verbose_name = 'Payroll Record'
        verbose_name_plural = 'Payroll Records'

    def __str__(self):
        return f"{self.employee.get_full_name()} — {self.get_month_display()} {self.year}"

    def compute_totals(self):
        self.gross_salary = (
            self.basic_salary + self.hra + self.transport_allowance +
            self.other_allowances + self.bonus
        )
        self.total_deductions = self.pf_deduction + self.tax_deduction + self.other_deductions
        self.net_salary = self.gross_salary - self.total_deductions

    def save(self, *args, **kwargs):
        self.compute_totals()
        super().save(*args, **kwargs)
