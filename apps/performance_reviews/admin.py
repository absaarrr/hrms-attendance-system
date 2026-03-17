from django.contrib import admin
from django.utils.html import format_html
from .models import PerformanceReview


@admin.register(PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display  = ['employee', 'period_type', 'period_start', 'period_end',
                     'overall_score_badge', 'supervisor_rating', 'is_published']
    list_filter   = ['period_type', 'is_published', 'employee__department']
    search_fields = ['employee__first_name', 'employee__last_name']
    readonly_fields = ['task_completion_score', 'attendance_score', 'efficiency_score',
                       'overall_score', 'total_tasks_completed', 'total_hours_worked',
                       'attendance_days', 'created_at', 'updated_at']
    list_per_page = 50

    def overall_score_badge(self, obj):
        grade, color = obj.overall_grade
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;border-radius:10px;font-weight:bold;">'
            '{} ({})</span>', color, obj.overall_score, grade)
    overall_score_badge.short_description = 'Score'
