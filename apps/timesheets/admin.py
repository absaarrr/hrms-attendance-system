from django.contrib import admin
from django.utils.html import format_html
from .models import DailyTaskUpdate


@admin.register(DailyTaskUpdate)
class DailyTaskUpdateAdmin(admin.ModelAdmin):
    list_display  = ['employee', 'date', 'project_name', 'task_id',
                     'hours_spent', 'progress_bar', 'status_badge', 'work_type']
    list_filter   = ['status', 'work_type', 'date', 'employee__department']
    search_fields = ['employee__first_name', 'employee__last_name',
                     'project_name', 'task_id', 'task_details']
    date_hierarchy = 'date'
    ordering       = ['-date', 'employee']
    list_per_page  = 50

    def progress_bar(self, obj):
        color = '#16a34a' if obj.progress_pct >= 80 else '#2563eb' if obj.progress_pct >= 40 else '#f59e0b'
        return format_html(
            '<div style="width:100px;background:#e2e8f0;border-radius:4px;height:10px;">'
            '<div style="width:{}px;background:{};border-radius:4px;height:10px;"></div>'
            '</div> {}%',
            obj.progress_pct, color, obj.progress_pct
        )
    progress_bar.short_description = 'Progress'

    def status_badge(self, obj):
        colors = {
            'completed':   ('#dcfce7', '#166534'),
            'in_progress': ('#dbeafe', '#1e40af'),
            'blocked':     ('#fee2e2', '#991b1b'),
            'not_started': ('#f1f5f9', '#475569'),
        }
        bg, fg = colors.get(obj.status, ('#f1f5f9', '#475569'))
        return format_html(
            '<span style="background:{};color:{};padding:2px 8px;border-radius:10px;font-size:0.75rem;">{}</span>',
            bg, fg, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
