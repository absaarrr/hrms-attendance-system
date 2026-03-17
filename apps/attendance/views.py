from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
import json
import calendar
from datetime import date, datetime, timedelta
from .models import Attendance
from .forms import AttendanceMarkForm, AttendanceApprovalForm
from apps.employees.models import Employee
from apps.accounts.models import UserProfile


def get_employee_from_user(user):
    try:
        return Employee.objects.get(user=user)
    except Employee.DoesNotExist:
        return None


def get_user_role(user):
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'admin' if user.is_superuser else 'employee'


@login_required
def attendance_mark(request):
    employee = get_employee_from_user(request.user)
    if not employee:
        messages.error(request, 'No employee profile linked to your account.')
        return redirect('dashboard:home')

    today = date.today()
    existing = Attendance.objects.filter(employee=employee, date=today).first()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'login':
            if existing:
                messages.warning(request, 'You have already marked your attendance today.')
            else:
                attendance = Attendance.objects.create(
                    employee=employee,
                    date=today,
                    login_time=timezone.now().time(),
                    status='pending'
                )
                messages.success(request, f'Login time marked: {attendance.login_time.strftime("%H:%M")}')
            return redirect('attendance:mark')

        elif action == 'logout':
            if existing and existing.login_time:
                existing.logout_time = timezone.now().time()
                existing.save()
                messages.success(request, f'Logout time marked: {existing.logout_time.strftime("%H:%M")}')
            else:
                messages.error(request, 'Please mark login first.')
            return redirect('attendance:mark')

        elif action == 'manual':
            form = AttendanceMarkForm(request.POST, instance=existing)
            if form.is_valid():
                att = form.save(commit=False)
                att.employee = employee
                att.save()
                messages.success(request, 'Attendance submitted successfully.')
                return redirect('attendance:history')
        else:
            form = AttendanceMarkForm(request.POST)
            if form.is_valid():
                att = form.save(commit=False)
                att.employee = employee
                # Check if already exists for that date
                existing_date = Attendance.objects.filter(employee=employee, date=att.date).first()
                if existing_date:
                    messages.warning(request, f'Attendance for {att.date} already exists. Edit it instead.')
                else:
                    att.save()
                    messages.success(request, 'Attendance submitted successfully.')
                return redirect('attendance:history')
    else:
        form = AttendanceMarkForm(instance=existing, initial={'date': today})

    return render(request, 'attendance/attendance_mark.html', {
        'form': form,
        'today': today,
        'existing': existing,
        'employee': employee,
    })


@login_required
def attendance_history(request):
    employee = get_employee_from_user(request.user)
    role = get_user_role(request.user)

    if role in ('admin', 'supervisor') and not employee:
        attendances = Attendance.objects.select_related('employee').order_by('-date')[:100]
    elif employee:
        attendances = Attendance.objects.filter(employee=employee).order_by('-date')
    else:
        attendances = Attendance.objects.none()

    return render(request, 'attendance/attendance_history.html', {
        'attendances': attendances,
        'employee': employee,
    })


@login_required
def attendance_calendar(request):
    employee = get_employee_from_user(request.user)
    if not employee:
        messages.error(request, 'No employee profile linked to your account.')
        return redirect('dashboard:home')

    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    # Get calendar data
    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdatescalendar(year, month)

    # Get attendance for this month
    attendances = Attendance.objects.filter(
        employee=employee,
        date__year=year,
        date__month=month
    )
    att_map = {a.date: a for a in attendances}

    # ── Timesheet overlay: fetch task counts + hours per day ─────────────────
    ts_map = {}
    ts_days_count = 0
    ts_total_hours = 0
    try:
        from apps.timesheets.models import DailyTaskUpdate
        from django.db.models import Sum, Count
        ts_qs = DailyTaskUpdate.objects.filter(
            employee=employee, date__year=year, date__month=month
        ).values('date').annotate(
            total_hours=Sum('hours_spent'),
            task_count=Count('id')
        )
        for row in ts_qs:
            ts_map[row['date']] = {
                'ts_hours': float(row['total_hours']),
                'ts_count': row['task_count'],
            }
        ts_days_count  = len(ts_map)
        ts_total_hours = sum(v['ts_hours'] for v in ts_map.values())
    except Exception:
        pass  # timesheets app not yet migrated — degrade gracefully
    # ─────────────────────────────────────────────────────────────────────────

    # Build calendar weeks
    weeks = []
    for week in month_days:
        week_data = []
        for day in week:
            att = att_map.get(day)
            ts  = ts_map.get(day, {'ts_hours': 0, 'ts_count': 0})
            week_data.append({
                'date':       day,
                'in_month':   day.month == month,
                'attendance': att,
                'is_today':   day == today,
                'is_future':  day > today,
                'ts_hours':   ts['ts_hours'],
                'ts_count':   ts['ts_count'],
            })
        weeks.append(week_data)

    # Prev/next month navigation
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1
    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    month_name = calendar.month_name[month]

    return render(request, 'attendance/attendance_calendar.html', {
        'weeks': weeks,
        'month_name': month_name,
        'year': year,
        'month': month,
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
        'employee': employee,
        'today': today,
        'ts_days_count':  ts_days_count,
        'ts_total_hours': ts_total_hours,
    })


@login_required
def attendance_approval(request):
    role = get_user_role(request.user)
    if role not in ('admin', 'supervisor'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    supervisor_emp = get_employee_from_user(request.user)

    if role == 'supervisor' and supervisor_emp:
        # Show only subordinates' attendance
        pending = Attendance.objects.filter(
            employee__supervisor=supervisor_emp,
            status='pending'
        ).select_related('employee', 'employee__department')
    else:
        # Admin sees all pending
        pending = Attendance.objects.filter(
            status='pending'
        ).select_related('employee', 'employee__department')

    return render(request, 'attendance/attendance_approval.html', {
        'pending_attendances': pending,
        'role': role,
    })


@login_required
def approve_attendance(request, pk):
    role = get_user_role(request.user)
    if role not in ('admin', 'supervisor'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    attendance = get_object_or_404(Attendance, pk=pk)
    supervisor_emp = get_employee_from_user(request.user)

    if request.method == 'POST':
        form = AttendanceApprovalForm(request.POST, instance=attendance)
        if form.is_valid():
            att = form.save(commit=False)
            att.approved_by = supervisor_emp
            att.approved_at = timezone.now()
            att.save()
            action = 'approved' if att.status == 'approved' else 'rejected'
            messages.success(request, f'Attendance {action} successfully.')
            return redirect('attendance:approval')
    else:
        form = AttendanceApprovalForm(instance=attendance)

    return render(request, 'attendance/attendance_approve_form.html', {
        'form': form,
        'attendance': attendance,
    })


@login_required
def attendance_api_events(request):
    """JSON endpoint for calendar events"""
    employee = get_employee_from_user(request.user)
    if not employee:
        return JsonResponse({'events': []})

    attendances = Attendance.objects.filter(employee=employee)
    status_colors = {
        'present': '#28a745',
        'approved': '#28a745',
        'absent': '#dc3545',
        'leave': '#ffc107',
        'pending': '#17a2b8',
        'rejected': '#6c757d',
        'half_day': '#fd7e14',
    }
    events = []
    for att in attendances:
        events.append({
            'title': att.get_status_display(),
            'start': str(att.date),
            'backgroundColor': status_colors.get(att.status, '#6c757d'),
            'borderColor': status_colors.get(att.status, '#6c757d'),
        })
    return JsonResponse({'events': events})
