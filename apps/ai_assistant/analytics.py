"""
Real-time analytics layer for the AI assistant.
Returns structured data for dashboard-style queries without generating files.
Used for quick inline answers like "who has lowest attendance?".
"""
from datetime import date, timedelta
from django.db.models import Count, Avg, Q, F
from django.contrib.auth.models import User


def get_low_attendance_employees(threshold: float = 0.8, month: date = None) -> list:
    """
    Return employees whose attendance rate is below `threshold` for the given month.
    Default: current month, below 80%.
    """
    from apps.employees.models import Employee
    from apps.attendance.models import Attendance

    today = date.today()
    start = (month or today).replace(day=1)
    end = today

    results = []
    for emp in Employee.objects.filter(is_active=True).select_related('department'):
        records = Attendance.objects.filter(employee=emp, date__gte=start, date__lte=end)
        total = records.count()
        if total == 0:
            continue
        present = records.filter(status__in=['present', 'approved']).count()
        rate = present / total
        if rate < threshold:
            results.append({
                'employee': emp.get_full_name(),
                'employee_id': emp.employee_id,
                'department': str(emp.department or 'N/A'),
                'present': present,
                'total': total,
                'rate': round(rate * 100, 1),
            })

    return sorted(results, key=lambda x: x['rate'])


def get_top_absent_employees(limit: int = 5, days: int = 30) -> list:
    """Return employees with most absences in the last N days."""
    from apps.attendance.models import Attendance

    start = date.today() - timedelta(days=days)
    qs = (
        Attendance.objects
        .filter(date__gte=start, status='absent')
        .values('employee__first_name', 'employee__last_name',
                'employee__employee_id', 'employee__department__name')
        .annotate(absent_days=Count('id'))
        .order_by('-absent_days')[:limit]
    )
    return [
        {
            'employee': f"{r['employee__first_name']} {r['employee__last_name']}",
            'employee_id': r['employee__employee_id'],
            'department': r['employee__department__name'] or 'N/A',
            'absent_days': r['absent_days'],
        }
        for r in qs
    ]


def get_department_attendance_rates(month: date = None) -> list:
    """Return attendance rate per department for the given month."""
    from apps.employees.models import Department
    from apps.attendance.models import Attendance

    today = date.today()
    start = (month or today).replace(day=1)

    dept_rates = []
    for dept in Department.objects.all():
        records = Attendance.objects.filter(
            employee__department=dept,
            date__gte=start, date__lte=today
        )
        total = records.count()
        present = records.filter(status__in=['present', 'approved']).count()
        rate = round(present / total * 100, 1) if total else 0
        emp_count = dept.employees.filter(is_active=True).count()
        dept_rates.append({
            'department': dept.name,
            'employees': emp_count,
            'total_records': total,
            'present': present,
            'attendance_rate': rate,
        })

    return sorted(dept_rates, key=lambda x: x['attendance_rate'], reverse=True)


def get_workload_distribution() -> list:
    """Return open task count per user."""
    try:
        from apps.tasks.models import Task
        workload = (
            User.objects
            .filter(assigned_tasks__is_active=True, assigned_tasks__state__is_closed=False)
            .annotate(open_tasks=Count('assigned_tasks'))
            .filter(open_tasks__gt=0)
            .order_by('-open_tasks')
        )
        return [
            {
                'user': u.get_full_name() or u.username,
                'open_tasks': u.open_tasks,
            }
            for u in workload
        ]
    except Exception:
        return []


def get_task_completion_stats(days: int = 30) -> dict:
    """Return task completion stats for the last N days."""
    try:
        from apps.tasks.models import Task
        start = date.today() - timedelta(days=days)
        total = Task.objects.filter(is_active=True, created_at__date__gte=start).count()
        completed = Task.objects.filter(
            is_active=True,
            created_at__date__gte=start,
            state__is_closed=True
        ).count()
        overdue = sum(
            1 for t in Task.objects.filter(is_active=True, state__is_closed=False)
            if t.is_overdue
        )
        return {
            'total': total,
            'completed': completed,
            'open': total - completed,
            'overdue': overdue,
            'completion_rate': round(completed / total * 100, 1) if total else 0,
        }
    except Exception:
        return {'total': 0, 'completed': 0, 'open': 0, 'overdue': 0, 'completion_rate': 0}


def get_headcount_by_department() -> list:
    """Return employee count grouped by department."""
    from apps.employees.models import Department
    return list(
        Department.objects
        .annotate(count=Count('employees', filter=Q(employees__is_active=True)))
        .values('name', 'count')
        .order_by('-count')
    )


def get_new_joiners(days: int = 30) -> list:
    """Return employees who joined in the last N days."""
    from apps.employees.models import Employee
    start = date.today() - timedelta(days=days)
    return list(
        Employee.objects
        .filter(is_active=True, date_of_joining__gte=start)
        .select_related('department')
        .values('first_name', 'last_name', 'employee_id', 'department__name', 'date_of_joining')
        .order_by('-date_of_joining')
    )


def get_today_summary() -> dict:
    """
    Quick snapshot for "what's happening today?" queries.
    Returns counts: present, absent, on_leave, total_employees.
    """
    from apps.employees.models import Employee
    from apps.attendance.models import Attendance

    today = date.today()
    total = Employee.objects.filter(is_active=True).count()
    att_today = Attendance.objects.filter(date=today)
    present = att_today.filter(status__in=['present', 'approved']).count()
    absent = att_today.filter(status='absent').count()
    on_leave = att_today.filter(status='leave').count()
    pending = att_today.filter(status='pending').count()
    not_marked = total - att_today.count()

    return {
        'date': today.strftime('%d %B %Y'),
        'total_employees': total,
        'present': present,
        'absent': absent,
        'on_leave': on_leave,
        'pending': pending,
        'not_marked': not_marked,
        'attendance_rate': round(present / total * 100, 1) if total else 0,
    }
