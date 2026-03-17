from django.contrib import admin
from django.utils.html import format_html
from .models import PayrollRecord


@admin.register(PayrollRecord)
class PayrollRecordAdmin(admin.ModelAdmin):
    list_display  = ['employee', 'month_year', 'basic_salary', 'gross_salary',
                     'net_salary', 'status_badge', 'paid_on']
    list_filter   = ['status', 'month', 'year', 'employee__department']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['gross_salary', 'total_deductions', 'net_salary', 'created_at', 'updated_at']
    date_hierarchy = None
    list_per_page  = 50

    fieldsets = [
        ('Employee & Period', {'fields': ['employee', 'month', 'year', 'days_worked', 'status', 'paid_on']}),
        ('Earnings', {'fields': ['basic_salary', 'hra', 'transport_allowance', 'other_allowances', 'bonus']}),
        ('Deductions', {'fields': ['pf_deduction', 'tax_deduction', 'other_deductions']}),
        ('Computed (auto)', {'fields': ['gross_salary', 'total_deductions', 'net_salary']}),
        ('Notes', {'fields': ['notes', 'generated_by', 'created_at', 'updated_at']}),
    ]

    def month_year(self, obj):
        return f"{obj.get_month_display()} {obj.year}"
    month_year.short_description = 'Period'

    def status_badge(self, obj):
        colors = {'draft': '#94a3b8', 'generated': '#2563eb', 'paid': '#16a34a'}
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:10px;font-size:0.75rem;">{}</span>',
            colors.get(obj.status, '#94a3b8'), obj.get_status_display())
    status_badge.short_description = 'Status'
