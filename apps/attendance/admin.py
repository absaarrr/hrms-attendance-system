from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'login_time', 'logout_time', 'status', 'working_hours', 'approved_by']
    list_filter = ['status', 'date', 'leave_type']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    date_hierarchy = 'date'
    raw_id_fields = ['employee', 'approved_by']
