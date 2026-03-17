from django.contrib import admin
from django.utils.html import format_html
from .models import LeaveType, LeaveAllocation, LeaveRequest


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display  = ['name', 'default_days', 'is_paid', 'is_active', 'color_badge']
    list_editable = ['default_days', 'is_paid', 'is_active']

    def color_badge(self, obj):
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;border-radius:10px;">{}</span>',
            obj.color, obj.color)
    color_badge.short_description = 'Color'


@admin.register(LeaveAllocation)
class LeaveAllocationAdmin(admin.ModelAdmin):
    list_display  = ['employee', 'leave_type', 'year', 'allocated_days']
    list_filter   = ['leave_type', 'year']
    search_fields = ['employee__first_name', 'employee__last_name']


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display  = ['employee', 'leave_type', 'start_date', 'end_date', 'total_days', 'status_badge']
    list_filter   = ['status', 'leave_type']
    search_fields = ['employee__first_name', 'employee__last_name']
    date_hierarchy = 'start_date'
    readonly_fields = ['total_days', 'reviewed_at']

    def status_badge(self, obj):
        colors = {'pending': '#f59e0b', 'approved': '#16a34a',
                  'rejected': '#dc2626', 'cancelled': '#94a3b8'}
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:10px;font-size:0.75rem;">{}</span>',
            colors.get(obj.status, '#94a3b8'), obj.get_status_display())
    status_badge.short_description = 'Status'
