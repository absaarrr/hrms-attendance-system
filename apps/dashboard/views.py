from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import date
from apps.employees.models import Employee, Department
from apps.attendance.models import Attendance
from apps.documents.models import Document
from apps.accounts.models import UserProfile


def get_user_role(user):
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'admin' if user.is_superuser else 'employee'


@login_required
def home(request):
    role = get_user_role(request.user)
    today = date.today()

    if role == 'admin' or request.user.is_superuser:
        return admin_dashboard(request, today)
    elif role == 'supervisor':
        return supervisor_dashboard(request, today)
    else:
        return employee_dashboard(request, today)


def admin_dashboard(request, today):
    total_employees = Employee.objects.filter(is_active=True).count()
    total_departments = Department.objects.count()
    total_documents = Document.objects.count()

    # Today's attendance stats
    today_attendance = Attendance.objects.filter(date=today)
    present_today = today_attendance.filter(status__in=['present', 'approved']).count()
    absent_today = today_attendance.filter(status='absent').count()
    on_leave_today = today_attendance.filter(status='leave').count()

    # Pending approvals
    pending_approvals = Attendance.objects.filter(status='pending').count()
    pending_list = Attendance.objects.filter(
        status='pending'
    ).select_related('employee').order_by('-date')[:5]

    # Recent employees
    recent_employees = Employee.objects.order_by('-created_at')[:5]

    # Monthly attendance summary
    month_start = today.replace(day=1)
    monthly_stats = {
        'present': Attendance.objects.filter(
            date__gte=month_start, status__in=['present', 'approved']
        ).count(),
        'absent': Attendance.objects.filter(
            date__gte=month_start, status='absent'
        ).count(),
        'leave': Attendance.objects.filter(
            date__gte=month_start, status='leave'
        ).count(),
    }

    return render(request, 'dashboard/admin_dashboard.html', {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'total_documents': total_documents,
        'present_today': present_today,
        'absent_today': absent_today,
        'on_leave_today': on_leave_today,
        'pending_approvals': pending_approvals,
        'pending_list': pending_list,
        'recent_employees': recent_employees,
        'monthly_stats': monthly_stats,
        'today': today,
        'role': 'admin',
    })


def supervisor_dashboard(request, today):
    try:
        supervisor_emp = Employee.objects.get(user=request.user)
        subordinates = Employee.objects.filter(supervisor=supervisor_emp, is_active=True)
        sub_count = subordinates.count()

        # Pending from subordinates
        pending = Attendance.objects.filter(
            employee__supervisor=supervisor_emp,
            status='pending'
        ).select_related('employee').order_by('-date')[:10]

        # Today's attendance of team
        team_today = Attendance.objects.filter(
            employee__supervisor=supervisor_emp,
            date=today
        ).select_related('employee')

    except Employee.DoesNotExist:
        supervisor_emp = None
        subordinates = Employee.objects.none()
        sub_count = 0
        pending = Attendance.objects.filter(status='pending').select_related('employee')[:10]
        team_today = Attendance.objects.none()

    return render(request, 'dashboard/supervisor_dashboard.html', {
        'supervisor_emp': supervisor_emp,
        'sub_count': sub_count,
        'pending': pending,
        'team_today': team_today,
        'today': today,
        'role': 'supervisor',
    })


def employee_dashboard(request, today):
    try:
        employee = Employee.objects.get(user=request.user)
        today_att = Attendance.objects.filter(employee=employee, date=today).first()
        recent_att = Attendance.objects.filter(employee=employee).order_by('-date')[:7]
        doc_count = Document.objects.filter(employee=employee).count()

        # This month stats
        month_start = today.replace(day=1)
        month_present = Attendance.objects.filter(
            employee=employee, date__gte=month_start,
            status__in=['present', 'approved']
        ).count()
        month_leave = Attendance.objects.filter(
            employee=employee, date__gte=month_start, status='leave'
        ).count()
        month_absent = Attendance.objects.filter(
            employee=employee, date__gte=month_start, status='absent'
        ).count()
    except Employee.DoesNotExist:
        employee = None
        today_att = None
        recent_att = []
        doc_count = 0
        month_present = month_leave = month_absent = 0

    return render(request, 'dashboard/employee_dashboard.html', {
        'employee': employee,
        'today_att': today_att,
        'recent_att': recent_att,
        'doc_count': doc_count,
        'month_present': month_present,
        'month_leave': month_leave,
        'month_absent': month_absent,
        'today': today,
        'role': 'employee',
    })
