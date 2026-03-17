"""
Timesheets / Daily Task Update views.
Integrates with the existing attendance calendar.
"""
import json
import calendar
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Avg, Q
from django.views.decorators.http import require_POST

from apps.employees.models import Employee
from apps.accounts.models import UserProfile
from .models import DailyTaskUpdate
from .forms import DailyTaskForm, TimesheetFilterForm


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_employee(user):
    try:
        return Employee.objects.get(user=user)
    except Employee.DoesNotExist:
        return None


def _get_role(user):
    try:
        return user.profile.role
    except Exception:
        return 'admin' if user.is_superuser else 'employee'


def _can_manage(user, employee):
    """Check if user can view/edit tasks for a given employee."""
    role = _get_role(user)
    if user.is_superuser or role == 'admin':
        return True
    my_emp = _get_employee(user)
    if role == 'supervisor' and my_emp:
        return employee.supervisor == my_emp or employee == my_emp
    return employee == my_emp


# ── Calendar with Timesheet overlay ──────────────────────────────────────────

@login_required
def timesheet_calendar(request):
    """
    Extended calendar view — shows attendance + timesheet dots.
    Clicking a date navigates to the daily form.
    """
    from apps.attendance.models import Attendance

    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile linked to your account.')
        return redirect('dashboard:home')

    today = date.today()
    year  = int(request.GET.get('year',  today.year))
    month = int(request.GET.get('month', today.month))

    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdatescalendar(year, month)

    # Attendance map
    attendances = Attendance.objects.filter(
        employee=employee, date__year=year, date__month=month)
    att_map = {a.date: a for a in attendances}

    # Timesheet map — hours + task count per day
    ts_qs = DailyTaskUpdate.objects.filter(
        employee=employee, date__year=year, date__month=month
    ).values('date').annotate(
        total_hours=Sum('hours_spent'),
        task_count=Count('id')
    )
    ts_map = {row['date']: row for row in ts_qs}

    # Build weeks
    weeks = []
    for week in month_days:
        week_data = []
        for day in week:
            ts = ts_map.get(day)
            week_data.append({
                'date':        day,
                'in_month':    day.month == month,
                'attendance':  att_map.get(day),
                'is_today':    day == today,
                'is_future':   day > today,
                'ts_hours':    ts['total_hours'] if ts else None,
                'ts_count':    ts['task_count']  if ts else 0,
            })
        weeks.append(week_data)

    # Month navigation
    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1)  if month == 12 else (year, month + 1)

    # Monthly summary
    month_summary = DailyTaskUpdate.objects.filter(
        employee=employee, date__year=year, date__month=month
    ).aggregate(
        total_hours=Sum('hours_spent'),
        total_tasks=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
    )

    return render(request, 'timesheets/calendar.html', {
        'weeks':        weeks,
        'month_name':   calendar.month_name[month],
        'year': year, 'month': month,
        'prev_year': prev_year, 'prev_month': prev_month,
        'next_year': next_year, 'next_month': next_month,
        'employee':     employee,
        'today':        today,
        'month_summary': month_summary,
    })


# ── Daily Task Form ───────────────────────────────────────────────────────────

@login_required
def daily_task_view(request, date_str):
    """
    Show and handle the daily task form for a given date.
    Multiple tasks per day are supported.
    """
    try:
        task_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        messages.error(request, 'Invalid date.')
        return redirect('timesheets:calendar')

    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile linked to your account.')
        return redirect('dashboard:home')

    # Future dates blocked
    if task_date > date.today():
        messages.warning(request, 'Cannot log tasks for future dates.')
        return redirect('timesheets:calendar')

    existing_tasks = DailyTaskUpdate.objects.filter(
        employee=employee, date=task_date
    ).order_by('created_at')

    if request.method == 'POST':
        form = DailyTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.employee = employee
            task.date     = task_date
            task.save()
            messages.success(request, f'Task logged for {task_date.strftime("%B %d, %Y")}.')
            return redirect('timesheets:daily', date_str=date_str)
    else:
        form = DailyTaskForm()

    day_total = existing_tasks.aggregate(h=Sum('hours_spent'))['h'] or Decimal('0')

    return render(request, 'timesheets/daily_form.html', {
        'form':           form,
        'task_date':      task_date,
        'existing_tasks': existing_tasks,
        'employee':       employee,
        'day_total':      day_total,
        'date_str':       date_str,
    })


@login_required
def edit_task(request, pk):
    task = get_object_or_404(DailyTaskUpdate, pk=pk)
    if not _can_manage(request.user, task.employee):
        messages.error(request, 'Permission denied.')
        return redirect('timesheets:calendar')

    if request.method == 'POST':
        form = DailyTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated.')
            return redirect('timesheets:daily', date_str=task.date.strftime('%Y-%m-%d'))
    else:
        form = DailyTaskForm(instance=task)

    return render(request, 'timesheets/edit_task.html', {
        'form': form, 'task': task
    })


@login_required
@require_POST
def delete_task(request, pk):
    task = get_object_or_404(DailyTaskUpdate, pk=pk)
    role = _get_role(request.user)
    emp  = _get_employee(request.user)
    if not (user_is_admin(request.user) or task.employee == emp):
        messages.error(request, 'Permission denied.')
        return redirect('timesheets:calendar')
    date_str = task.date.strftime('%Y-%m-%d')
    task.delete()
    messages.success(request, 'Task entry deleted.')
    return redirect('timesheets:daily', date_str=date_str)


def user_is_admin(user):
    if user.is_superuser:
        return True
    try:
        return user.profile.role == 'admin'
    except Exception:
        return False


# ── My Tasks History ──────────────────────────────────────────────────────────

@login_required
def my_tasks(request):
    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile linked to your account.')
        return redirect('dashboard:home')

    form = TimesheetFilterForm(request.GET or None)
    qs   = DailyTaskUpdate.objects.filter(employee=employee).order_by('-date')

    if form.is_valid():
        if form.cleaned_data.get('date_from'):
            qs = qs.filter(date__gte=form.cleaned_data['date_from'])
        if form.cleaned_data.get('date_to'):
            qs = qs.filter(date__lte=form.cleaned_data['date_to'])
        if form.cleaned_data.get('project'):
            qs = qs.filter(project_name__icontains=form.cleaned_data['project'])
        if form.cleaned_data.get('status'):
            qs = qs.filter(status=form.cleaned_data['status'])

    # Summary stats
    stats = qs.aggregate(
        total_hours=Sum('hours_spent'),
        total_tasks=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        avg_progress=Avg('progress_pct'),
    )

    # Group by date for display — include per-day totals
    grouped = {}
    for task in qs.select_related('employee'):
        grouped.setdefault(task.date, {'tasks': [], 'day_total': Decimal('0')})
        grouped[task.date]['tasks'].append(task)
        grouped[task.date]['day_total'] += task.hours_spent
    grouped = dict(sorted(grouped.items(), reverse=True))

    return render(request, 'timesheets/my_tasks.html', {
        'form':     form,
        'grouped':  grouped,
        'stats':    stats,
        'employee': employee,
    })


# ── Reports ───────────────────────────────────────────────────────────────────

@login_required
def report_view(request):
    """Role-scoped timesheet report with charts and Excel export."""
    role     = _get_role(request.user)
    my_emp   = _get_employee(request.user)

    # Determine which employees are in scope
    if user_is_admin(request.user):
        scope_qs = Employee.objects.filter(is_active=True).select_related('department')
    elif role == 'supervisor' and my_emp:
        scope_qs = Employee.objects.filter(
            Q(supervisor=my_emp) | Q(pk=my_emp.pk), is_active=True
        ).select_related('department')
    else:
        scope_qs = Employee.objects.filter(pk=my_emp.pk) if my_emp else Employee.objects.none()

    form = TimesheetFilterForm(request.GET or None)
    qs   = DailyTaskUpdate.objects.filter(
        employee__in=scope_qs
    ).select_related('employee', 'employee__department').order_by('-date', 'employee')

    # Filters
    if form.is_valid():
        cd = form.cleaned_data
        if cd.get('date_from'): qs = qs.filter(date__gte=cd['date_from'])
        if cd.get('date_to'):   qs = qs.filter(date__lte=cd['date_to'])
        if cd.get('project'):   qs = qs.filter(project_name__icontains=cd['project'])
        if cd.get('status'):    qs = qs.filter(status=cd['status'])
        if cd.get('employee_id'):
            qs = qs.filter(employee_id=cd['employee_id'])

    # Excel export
    if request.GET.get('export') == 'excel':
        return _export_excel(qs)

    # ── Analytics ──
    # Hours per employee (top 15)
    hours_by_emp = list(
        qs.values('employee__first_name', 'employee__last_name')
          .annotate(total=Sum('hours_spent'))
          .order_by('-total')[:15]
    )
    emp_labels  = [f"{r['employee__first_name']} {r['employee__last_name']}" for r in hours_by_emp]
    emp_hours   = [float(r['total']) for r in hours_by_emp]

    # Tasks per project (top 10)
    by_project = list(
        qs.values('project_name')
          .annotate(cnt=Count('id'), hrs=Sum('hours_spent'))
          .order_by('-hrs')[:10]
    )
    proj_labels = [r['project_name'] for r in by_project]
    proj_hours  = [float(r['hrs']) for r in by_project]

    # Status breakdown
    status_data = list(
        qs.values('status').annotate(cnt=Count('id')).order_by('status')
    )
    status_labels  = [r['status'].replace('_', ' ').title() for r in status_data]
    status_counts  = [r['cnt'] for r in status_data]

    # Daily hours (last 14 days trend)
    today = date.today()
    daily_trend = list(
        qs.filter(date__gte=today - timedelta(days=13))
          .values('date')
          .annotate(hrs=Sum('hours_spent'))
          .order_by('date')
    )
    trend_labels = [r['date'].strftime('%b %d') for r in daily_trend]
    trend_hours  = [float(r['hrs']) for r in daily_trend]

    # Summary KPIs
    summary = qs.aggregate(
        total_hours=Sum('hours_spent'),
        total_tasks=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        blocked=Count('id', filter=Q(status='blocked')),
        avg_progress=Avg('progress_pct'),
    )

    return render(request, 'timesheets/report.html', {
        'form':          form,
        'tasks':         qs[:200],   # cap table rows
        'summary':       summary,
        'scope_employees': scope_qs,
        'role':          role,
        # Chart data (JSON)
        'emp_labels':    json.dumps(emp_labels),
        'emp_hours':     json.dumps(emp_hours),
        'proj_labels':   json.dumps(proj_labels),
        'proj_hours':    json.dumps(proj_hours),
        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_counts),
        'trend_labels':  json.dumps(trend_labels),
        'trend_hours':   json.dumps(trend_hours),
    })


def _export_excel(qs):
    """Export queryset as Excel file using openpyxl."""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        return HttpResponse(
            'openpyxl not installed. Run: pip install openpyxl',
            content_type='text/plain', status=500
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Daily Task Report'

    # Header style
    header_fill = PatternFill(start_color='1E293B', end_color='1E293B', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    headers = ['Employee', 'Date', 'Project', 'Task ID',
               'Task Details', 'Hours', 'Progress %', 'Status', 'Work Type']

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    # Column widths
    widths = [22, 12, 18, 12, 45, 8, 12, 14, 14]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    # Data rows
    STATUS_COLORS = {
        'completed':   'DCFCE7',
        'in_progress': 'DBEAFE',
        'blocked':     'FEE2E2',
        'not_started': 'F1F5F9',
    }
    for row_num, t in enumerate(qs, 2):
        fill = PatternFill(
            start_color=STATUS_COLORS.get(t.status, 'FFFFFF'),
            end_color=STATUS_COLORS.get(t.status, 'FFFFFF'),
            fill_type='solid'
        )
        row = [
            t.employee.get_full_name(),
            t.date.strftime('%d %b %Y'),
            t.project_name,
            t.task_id or '—',
            t.task_details,
            float(t.hours_spent),
            f'{t.progress_pct}%',
            t.get_status_display(),
            t.get_work_type_display(),
        ]
        for col, val in enumerate(row, 1):
            cell = ws.cell(row=row_num, column=col, value=val)
            cell.fill = fill

    # Auto-filter
    ws.auto_filter.ref = f'A1:I{len(list(qs)) + 1}'

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = (
        f'attachment; filename="timesheet_report_{date.today()}.xlsx"'
    )
    wb.save(response)
    return response


# ── Team Report (Supervisor) ─────────────────────────────────────────────────

@login_required
def team_report(request):
    """Quick team summary for supervisors."""
    my_emp = _get_employee(request.user)
    role   = _get_role(request.user)
    if not my_emp or role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('timesheets:my_tasks')

    today      = date.today()
    week_start = today - timedelta(days=today.weekday())

    if user_is_admin(request.user):
        team = Employee.objects.filter(is_active=True).select_related('department')
    else:
        team = Employee.objects.filter(
            Q(supervisor=my_emp) | Q(pk=my_emp.pk), is_active=True
        )

    # Per-employee summary this week
    members = []
    for emp in team:
        wk = DailyTaskUpdate.objects.filter(
            employee=emp, date__gte=week_start
        ).aggregate(
            hours=Sum('hours_spent'),
            tasks=Count('id'),
            done=Count('id', filter=Q(status='completed'))
        )
        today_tasks = DailyTaskUpdate.objects.filter(
            employee=emp, date=today
        ).count()
        members.append({
            'employee':    emp,
            'week_hours':  wk['hours'] or 0,
            'week_tasks':  wk['tasks'] or 0,
            'week_done':   wk['done'] or 0,
            'today_count': today_tasks,
        })

    members.sort(key=lambda x: x['week_hours'], reverse=True)

    return render(request, 'timesheets/team_report.html', {
        'members':    members,
        'week_start': week_start,
        'today':      today,
        'role':       role,
    })


# ── AJAX: calendar dots ───────────────────────────────────────────────────────

@login_required
def api_month_data(request):
    """JSON: timesheet summary dots for calendar month."""
    employee = _get_employee(request.user)
    if not employee:
        return JsonResponse({'data': []})
    year  = int(request.GET.get('year',  date.today().year))
    month = int(request.GET.get('month', date.today().month))
    qs = DailyTaskUpdate.objects.filter(
        employee=employee, date__year=year, date__month=month
    ).values('date').annotate(hours=Sum('hours_spent'), cnt=Count('id'))
    data = [{'date': str(r['date']), 'hours': float(r['hours']), 'count': r['cnt']} for r in qs]
    return JsonResponse({'data': data})
