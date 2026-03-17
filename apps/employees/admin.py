from django.contrib import admin
from .models import Employee, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = [
        'employee_id', 'first_name', 'last_name',
        'employee_email', 'department', 'is_active', 'date_of_joining'
    ]
    list_filter = ['department', 'is_active', 'gender', 'blood_group']
    search_fields = ['employee_id', 'first_name', 'last_name', 'employee_email']
    raw_id_fields = ['user', 'supervisor']
    fieldsets = (
        ('Personal Info', {
            'fields': (
                'user', 'employee_id', 'title', 'first_name', 'last_name',
                'employee_email', 'personal_email', 'phone', 'photo',
                'gender', 'nationality', 'date_of_birth', 'blood_group', 'age',
                'marital_status', 'address'
            )
        }),
        ('Employment Info', {
            'fields': (
                'company_email', 'date_of_joining', 'department', 'supervisor',
                'client', 'probation_from_date', 'probation_to_date',
                'pf_code', 'project', 'business_title', 'business_unit',
                'location', 'role', 'is_active'
            )
        }),
        ('Identification', {
            'fields': ('aadhar_number', 'pan_number')
        }),
    )
