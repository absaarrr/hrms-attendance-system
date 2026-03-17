"""
Tool router: maps parsed intents to HRMS actions.
Each tool function returns a dict:
  {
    'success': bool,
    'message': str,          # human-readable response
    'data': dict,            # structured data for UI
    'action_logged': bool,   # whether audit log was created
  }
"""
from datetime import date, timedelta
from django.contrib.auth.models import User
from django.db.models import Q, Count, Avg

from apps.employees.models import Employee, Department
from apps.attendance.models import Attendance
from apps.ai_audit.utils import log_ai_action
from apps.ai_assistant import analytics

try:
    from apps.tasks.models import Task, TaskState, TaskType, Priority, Severity
    TASKS_AVAILABLE = True
except ImportError:
    TASKS_AVAILABLE = False

try:
    from apps.timesheets.models import DailyTaskUpdate
    TIMESHEETS_AVAILABLE = True
except ImportError:
    TIMESHEETS_AVAILABLE = False


# ─── Router ────────────────────────────────────────────────────────────────────

def route_intent(intent_data: dict, user) -> dict:
    """Main router — dispatches to the correct tool."""
    intent = intent_data.get('intent', 'unknown')
    data = intent_data.get('data', {})

    router = {
        'get_employees':           lambda: get_employees(data, user),
        'get_employee_detail':     lambda: get_employee_detail(data, user),
        'get_absent_today':        lambda: get_absent_today(data, user),
        'get_attendance_summary':  lambda: get_attendance_summary(data, user),
        'create_employee':         lambda: create_employee(data, user),
        'update_employee':         lambda: update_employee(data, user),
        'assign_task':             lambda: assign_task(data, user),
        'create_task':             lambda: create_task(data, user),
        'get_tasks':               lambda: get_tasks(data, user),
        'get_workload':            lambda: get_workload(data, user),
        'get_department_stats':    lambda: get_department_stats(data, user),
        'generate_report':         lambda: trigger_report(data, user),
        # Analytics intents
        'get_low_attendance':      lambda: get_low_attendance(data, user),
        'get_today_summary':       lambda: get_today_summary_tool(data, user),
        'get_new_joiners':         lambda: get_new_joiners_tool(data, user),
        'get_task_stats':          lambda: get_task_stats_tool(data, user),
        # Timesheet intents
        'get_daily_tasks':         lambda: get_daily_task_summary(data, user),
        'get_top_workers':         lambda: get_top_workers(data, user),
        'get_active_projects':     lambda: get_active_projects(data, user),
        'unknown':                 lambda: unknown_intent(data, user),
    }

    handler = router.get(intent, lambda: unknown_intent(data, user))
    try:
        return handler()
    except Exception as e:
        return _err(f'Tool execution error: {str(e)}')


# ─── Helpers ───────────────────────────────────────────────────────────────────

def _ok(message, data=None, logged=False):
    return {'success': True, 'message': message, 'data': data or {}, 'action_logged': logged}

def _err(message, data=None):
    return {'success': False, 'message': message, 'data': data or {}, 'action_logged': False}

def _role(user):
    if user.is_superuser:
        return 'admin'
    try:
        return user.profile.role
    except Exception:
        return 'employee'


# ─── Tools ─────────────────────────────────────────────────────────────────────

def get_employees(data: dict, user) -> dict:
    role = _role(user)
    qs = Employee.objects.select_related('department').filter(is_active=True)

    if role == 'employee':
        # Employees can only see themselves
        try:
            emp = user.employee_profile
            qs = qs.filter(pk=emp.pk)
        except Exception:
            return _err("No employee profile found for your account.")

    elif role == 'supervisor':
        try:
            sup = user.employee_profile
            qs = qs.filter(supervisor=sup)
        except Exception:
            pass

    if data.get('department'):
        qs = qs.filter(department__name__icontains=data['department'])
    if data.get('name'):
        qs = qs.filter(
            Q(first_name__icontains=data['name']) | Q(last_name__icontains=data['name'])
        )

    employees = list(qs.values(
        'id', 'employee_id', 'first_name', 'last_name',
        'department__name', 'role', 'is_active'
    ))

    if not employees:
        dept_filter = f" in {data['department']}" if data.get('department') else ""
        return _ok(f"No active employees found{dept_filter}.", {'employees': []})

    dept_filter = f" in **{data['department']}**" if data.get('department') else ""
    msg = f"Found **{len(employees)}** employee(s){dept_filter}:"
    for e in employees[:10]:
        dept = e.get('department__name') or 'No Dept'
        msg += f"\n• {e['first_name']} {e['last_name']} ({e['employee_id']}) — {dept}"
    if len(employees) > 10:
        msg += f"\n_...and {len(employees) - 10} more._"

    return _ok(msg, {'employees': employees})


def get_employee_detail(data: dict, user) -> dict:
    name = data.get('name', '')
    if not name:
        return _err("Please specify an employee name.")

    qs = Employee.objects.select_related('department', 'supervisor').filter(
        Q(first_name__icontains=name) | Q(last_name__icontains=name) |
        Q(employee_id__icontains=name)
    )
    if not qs.exists():
        return _err(f"No employee found matching **{name}**.")

    emp = qs.first()
    msg = (
        f"**{emp.get_full_name()}** ({emp.employee_id})\n"
        f"• Department: {emp.department or 'N/A'}\n"
        f"• Role: {emp.role or 'N/A'}\n"
        f"• Joined: {emp.date_of_joining or 'N/A'}\n"
        f"• Email: {emp.employee_email}\n"
        f"• Status: {'Active' if emp.is_active else 'Inactive'}"
    )
    return _ok(msg, {'employee': {'id': emp.pk, 'name': emp.get_full_name(), 'department': str(emp.department)}})


def get_absent_today(data: dict, user) -> dict:
    today = date.today()
    status_filter = data.get('status', 'absent')
    role = _role(user)

    all_employees = Employee.objects.filter(is_active=True)
    if role == 'supervisor':
        try:
            sup = user.employee_profile
            all_employees = all_employees.filter(supervisor=sup)
        except Exception:
            pass
    elif role == 'employee':
        try:
            all_employees = all_employees.filter(pk=user.employee_profile.pk)
        except Exception:
            pass

    present_ids = Attendance.objects.filter(
        date=today, status__in=['present', 'approved']
    ).values_list('employee_id', flat=True)

    if status_filter == 'present':
        target = all_employees.filter(pk__in=present_ids)
        label = 'present'
    else:
        target = all_employees.exclude(pk__in=present_ids)
        label = 'absent'

    names = [f"• {e.get_full_name()} ({e.employee_id})" for e in target]
    count = len(names)

    if count == 0:
        return _ok(f"All employees are {'present' if label == 'present' else 'accounted for'} today! ✅")

    msg = f"**{count}** employee(s) {label} today ({today:%d %b %Y}):\n" + "\n".join(names[:15])
    if count > 15:
        msg += f"\n_...and {count - 15} more._"
    return _ok(msg, {'count': count, 'status': label, 'date': str(today)})


def get_attendance_summary(data: dict, user) -> dict:
    period = data.get('period', 'monthly')
    today = date.today()

    if period == 'today':
        start = today
    elif period == 'weekly':
        start = today - timedelta(days=7)
    else:
        start = today.replace(day=1)

    role = _role(user)
    qs = Attendance.objects.filter(date__gte=start, date__lte=today)

    if role == 'employee':
        try:
            qs = qs.filter(employee=user.employee_profile)
        except Exception:
            return _err("No employee profile found.")
    elif role == 'supervisor':
        try:
            sup = user.employee_profile
            qs = qs.filter(employee__supervisor=sup)
        except Exception:
            pass

    total = qs.count()
    present = qs.filter(status__in=['present', 'approved']).count()
    absent = qs.filter(status='absent').count()
    on_leave = qs.filter(status='leave').count()
    pending = qs.filter(status='pending').count()

    pct = round((present / total * 100), 1) if total > 0 else 0
    period_label = {'today': 'Today', 'weekly': 'Last 7 Days', 'monthly': 'This Month'}.get(period, period)

    msg = (
        f"📊 **Attendance Summary — {period_label}**\n"
        f"• Total records: {total}\n"
        f"• Present / Approved: {present} ({pct}%)\n"
        f"• Absent: {absent}\n"
        f"• On Leave: {on_leave}\n"
        f"• Pending: {pending}"
    )
    return _ok(msg, {'total': total, 'present': present, 'absent': absent, 'leave': on_leave, 'period': period})


def create_employee(data: dict, user) -> dict:
    role = _role(user)
    if role not in ('admin', 'supervisor') and not user.is_superuser:
        return _err("Permission denied. Only Admin or Supervisor can create employees.")

    first_name = data.get('first_name', '').strip()
    last_name = data.get('last_name', '').strip()
    dept_name = data.get('department', '').strip()

    if not first_name or not last_name:
        return _err("Please provide both first and last name for the employee.")
    if not dept_name:
        return _err("Please specify which department to add the employee to.")

    # Find or create department
    dept = Department.objects.filter(name__icontains=dept_name).first()
    if not dept:
        dept = Department.objects.create(name=dept_name.title())

    # Generate employee ID
    last_emp = Employee.objects.order_by('-id').first()
    next_id = (last_emp.id + 1) if last_emp else 1
    emp_id = f"EMP{next_id:04d}"

    # Ensure unique email
    base_email = f"{first_name.lower()}.{last_name.lower()}@company.com"
    email = base_email
    counter = 1
    while Employee.objects.filter(employee_email=email).exists():
        email = f"{first_name.lower()}.{last_name.lower()}{counter}@company.com"
        counter += 1

    prev_state = {}
    emp = Employee.objects.create(
        employee_id=emp_id,
        first_name=first_name.title(),
        last_name=last_name.title(),
        employee_email=email,
        department=dept,
    )

    log_ai_action(
        action_type='create',
        model_name='Employee',
        object_id=emp.pk,
        previous_state=prev_state,
        new_state={'first_name': emp.first_name, 'last_name': emp.last_name, 'department': str(dept)},
        user=user,
        object_repr=str(emp),
    )

    msg = (
        f"✅ Employee **{emp.get_full_name()}** created successfully!\n"
        f"• ID: `{emp_id}`\n"
        f"• Department: {dept.name}\n"
        f"• Email: {email}\n"
        f"_You can edit full details from the Employees section._"
    )
    return _ok(msg, {'employee_id': emp.pk, 'name': emp.get_full_name()}, logged=True)


def update_employee(data: dict, user) -> dict:
    role = _role(user)
    if role not in ('admin', 'supervisor') and not user.is_superuser:
        return _err("Permission denied.")

    emp_id = data.get('employee_id') or data.get('id')
    name = data.get('name', '')

    emp = None
    if emp_id:
        emp = Employee.objects.filter(pk=emp_id).first() or Employee.objects.filter(employee_id=emp_id).first()
    if not emp and name:
        emp = Employee.objects.filter(
            Q(first_name__icontains=name) | Q(last_name__icontains=name)
        ).first()

    if not emp:
        return _err("Employee not found. Please specify employee ID or full name.")

    prev_state = {
        'department': str(emp.department),
        'role': emp.role,
        'is_active': emp.is_active,
    }
    changed = []

    if data.get('department'):
        dept = Department.objects.filter(name__icontains=data['department']).first()
        if dept:
            emp.department = dept
            changed.append(f"department → {dept.name}")

    if data.get('role'):
        emp.role = data['role']
        changed.append(f"role → {data['role']}")

    if not changed:
        return _err("No valid fields to update were provided.")

    emp.save()
    log_ai_action(
        action_type='update',
        model_name='Employee',
        object_id=emp.pk,
        previous_state=prev_state,
        new_state={'department': str(emp.department), 'role': emp.role},
        user=user,
        object_repr=str(emp),
    )

    return _ok(f"✅ Employee **{emp.get_full_name()}** updated:\n" + "\n".join(f"• {c}" for c in changed), logged=True)


def create_task(data: dict, user) -> dict:
    if not TASKS_AVAILABLE:
        return _err("Tasks module is not installed.")

    title = data.get('title', '').strip()
    if not title:
        return _err("Please provide a task title.")

    assigned_name = data.get('assigned_to', '').strip()
    assigned_user = None
    if assigned_name:
        assigned_user = User.objects.filter(
            Q(first_name__icontains=assigned_name) |
            Q(last_name__icontains=assigned_name) |
            Q(username__icontains=assigned_name)
        ).first()

    # Get defaults
    default_state = TaskState.objects.filter(is_active=True, is_closed=False).first()
    default_priority = Priority.objects.filter(is_active=True).order_by('level').first()
    default_severity = Severity.objects.filter(is_active=True).first()
    default_type = TaskType.objects.filter(is_active=True).first()

    if not default_state:
        return _err("No active task states configured. Please set up task states first.")

    task = Task.objects.create(
        title=title,
        description=data.get('description', f'Task created by AI Assistant: {title}'),
        owner=user,
        assigned_to=assigned_user,
        state=default_state,
        priority=default_priority,
        severity=default_severity,
        task_type=default_type,
    )

    log_ai_action(
        action_type='create',
        model_name='Task',
        object_id=task.pk,
        new_state={'title': task.title, 'assigned_to': str(assigned_user), 'state': str(default_state)},
        user=user,
        object_repr=str(task),
    )

    assignee_msg = f"assigned to **{assigned_user.get_full_name() or assigned_user.username}**" if assigned_user else "unassigned"
    msg = f"✅ Task **{task.ticket_number}** created successfully!\n• Title: {title}\n• Status: {assignee_msg}"
    return _ok(msg, {'task_id': task.pk, 'ticket_number': task.ticket_number}, logged=True)


def assign_task(data: dict, user) -> dict:
    if not TASKS_AVAILABLE:
        return _err("Tasks module is not installed.")

    title = data.get('title', '')
    assigned_name = data.get('assigned_to', '')

    if not title:
        return _err("Please specify the task title or ticket number.")
    if not assigned_name:
        return _err("Please specify who to assign the task to.")

    task = Task.objects.filter(
        Q(title__icontains=title) | Q(ticket_number__icontains=title)
    ).first()
    if not task:
        return _err(f"Task matching **'{title}'** not found.")

    assignee = User.objects.filter(
        Q(first_name__icontains=assigned_name) |
        Q(last_name__icontains=assigned_name) |
        Q(username__icontains=assigned_name)
    ).first()
    if not assignee:
        return _err(f"User **'{assigned_name}'** not found.")

    prev = {'assigned_to': str(task.assigned_to)}
    task.assigned_to = assignee
    task.save(update_fields=['assigned_to', 'updated_at'])

    log_ai_action(
        action_type='update',
        model_name='Task',
        object_id=task.pk,
        previous_state=prev,
        new_state={'assigned_to': str(assignee)},
        user=user,
        object_repr=str(task),
    )

    return _ok(
        f"✅ Task **{task.ticket_number}** assigned to **{assignee.get_full_name() or assignee.username}**.",
        logged=True
    )


def get_tasks(data: dict, user) -> dict:
    if not TASKS_AVAILABLE:
        return _err("Tasks module is not installed.")

    role = _role(user)
    qs = Task.objects.select_related('state', 'priority', 'assigned_to', 'owner').filter(is_active=True)

    if role == 'employee':
        qs = qs.filter(Q(owner=user) | Q(assigned_to=user))

    if data.get('state'):
        qs = qs.filter(state__name__icontains=data['state'])
    if data.get('assigned_to'):
        qs = qs.filter(
            Q(assigned_to__first_name__icontains=data['assigned_to']) |
            Q(assigned_to__last_name__icontains=data['assigned_to'])
        )

    tasks = list(qs[:15])
    if not tasks:
        return _ok("No tasks found matching your criteria.")

    msg = f"📋 **{len(tasks)} Task(s) found:**\n"
    for t in tasks:
        assignee = t.assigned_to.get_full_name() if t.assigned_to else 'Unassigned'
        state = str(t.state) if t.state else 'No State'
        msg += f"• `{t.ticket_number}` — {t.title[:40]} | {state} | {assignee}\n"
    return _ok(msg, {'count': len(tasks)})


def get_workload(data: dict, user) -> dict:
    if not TASKS_AVAILABLE:
        return _err("Tasks module is not installed.")

    workload = (
        User.objects.filter(
            assigned_tasks__is_active=True,
            assigned_tasks__state__is_closed=False
        )
        .annotate(open_tasks=Count('assigned_tasks'))
        .filter(open_tasks__gt=0)
        .order_by('-open_tasks')[:10]
    )

    if not workload:
        return _ok("No active task assignments found.")

    msg = "👷 **Current Workload Distribution:**\n"
    for u in workload:
        bar = '█' * min(u.open_tasks, 10)
        msg += f"• {u.get_full_name() or u.username}: {bar} ({u.open_tasks} tasks)\n"
    return _ok(msg, {'workload': [{'user': u.get_full_name() or u.username, 'tasks': u.open_tasks} for u in workload]})


def get_department_stats(data: dict, user) -> dict:
    role = _role(user)
    if role == 'employee':
        return _err("Permission denied. Department stats are for Admins and Supervisors.")

    departments = Department.objects.annotate(
        employee_count=Count('employees', filter=Q(employees__is_active=True))
    ).order_by('-employee_count')

    msg = "🏢 **Department Statistics:**\n"
    for d in departments:
        msg += f"• {d.name}: {d.employee_count} employee(s)\n"

    return _ok(msg, {'departments': [{'name': d.name, 'count': d.employee_count} for d in departments]})


def trigger_report(data: dict, user) -> dict:
    """Dispatch to report generator (imported lazily to avoid circular imports)."""
    from apps.ai_assistant.reports import generate_report
    return generate_report(data, user)


def unknown_intent(data: dict, user) -> dict:
    suggestions = [
        '"Who is absent today?"',
        '"Show attendance this month"',
        '"List employees in IT"',
        '"Create task for server outage"',
        '"Generate attendance report"',
        '"Show workload distribution"',
    ]
    msg = (
        "🤔 I'm not sure I understood that. Here are some things I can help with:\n"
        + "\n".join(f"• {s}" for s in suggestions)
    )
    return _ok(msg)


# ─── Analytics Tool Wrappers ───────────────────────────────────────────────────

def get_low_attendance(data: dict, user) -> dict:
    role = _role(user)
    if role == 'employee':
        return _err("Permission denied. Only Admins and Supervisors can view low attendance reports.")

    threshold = float(data.get('threshold', 0.8))
    results = analytics.get_low_attendance_employees(threshold=threshold)

    if not results:
        return _ok(f"✅ Great news! All employees have attendance above {int(threshold*100)}% this month.")

    msg = f"⚠️ **{len(results)} employee(s) below {int(threshold*100)}% attendance this month:**\n"
    for r in results:
        msg += f"• **{r['employee']}** ({r['department']}) — {r['rate']}% ({r['present']}/{r['total']} days)\n"

    return _ok(msg, {'employees': results})


def get_today_summary_tool(data: dict, user) -> dict:
    summary = analytics.get_today_summary()
    msg = (
        f"📅 **Today's Summary — {summary['date']}**\n"
        f"• Total Employees: {summary['total_employees']}\n"
        f"• Present / Approved: **{summary['present']}** ({summary['attendance_rate']}%)\n"
        f"• Absent: {summary['absent']}\n"
        f"• On Leave: {summary['on_leave']}\n"
        f"• Pending Approval: {summary['pending']}\n"
        f"• Not Marked Yet: {summary['not_marked']}"
    )
    return _ok(msg, summary)


def get_new_joiners_tool(data: dict, user) -> dict:
    role = _role(user)
    if role == 'employee':
        return _err("Permission denied.")

    days = int(data.get('days', 30))
    joiners = analytics.get_new_joiners(days=days)

    if not joiners:
        return _ok(f"No new joiners in the last {days} days.")

    msg = f"🆕 **{len(joiners)} new joiner(s) in the last {days} days:**\n"
    for j in joiners:
        msg += f"• {j['first_name']} {j['last_name']} ({j['employee_id']}) — {j['department__name'] or 'N/A'} — Joined: {j['date_of_joining']}\n"

    return _ok(msg, {'joiners': joiners})


def get_task_stats_tool(data: dict, user) -> dict:
    days = int(data.get('days', 30))
    stats = analytics.get_task_completion_stats(days=days)

    if stats['total'] == 0:
        return _ok(f"No tasks found in the last {days} days.")

    msg = (
        f"📊 **Task Stats — Last {days} Days**\n"
        f"• Total: {stats['total']}\n"
        f"• Completed: {stats['completed']} ({stats['completion_rate']}%)\n"
        f"• Open: {stats['open']}\n"
        f"• Overdue: **{stats['overdue']}**"
    )
    return _ok(msg, stats)


# ── Timesheet / Daily Task Tools ──────────────────────────────────────────────

def get_daily_task_summary(data: dict, user) -> dict:
    """AI tool: show today's or a specific date's timesheet summary."""
    if not TIMESHEETS_AVAILABLE:
        return _err("Timesheet module not available.")

    from datetime import date as dt_date
    from django.db.models import Sum, Count, Q

    target_date = data.get('date')
    if target_date:
        try:
            from datetime import datetime
            target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
        except Exception:
            target_date = dt_date.today()
    else:
        target_date = dt_date.today()

    role = _get_role_str(user)
    if user.is_superuser or role == 'admin':
        qs = DailyTaskUpdate.objects.filter(date=target_date)
    elif role == 'supervisor':
        from apps.employees.models import Employee
        try:
            my_emp = Employee.objects.get(user=user)
            team_ids = list(Employee.objects.filter(supervisor=my_emp).values_list('id', flat=True))
            team_ids.append(my_emp.id)
            qs = DailyTaskUpdate.objects.filter(date=target_date, employee_id__in=team_ids)
        except Exception:
            qs = DailyTaskUpdate.objects.filter(date=target_date)
    else:
        from apps.employees.models import Employee
        try:
            emp = Employee.objects.get(user=user)
            qs = DailyTaskUpdate.objects.filter(date=target_date, employee=emp)
        except Exception:
            qs = DailyTaskUpdate.objects.none()

    qs = qs.select_related('employee')
    stats = qs.aggregate(
        total_hours=Sum('hours_spent'),
        total_tasks=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
    )

    if stats['total_tasks'] == 0:
        return _ok(f"📋 No timesheet entries found for {target_date.strftime('%B %d, %Y')}.")

    msg = (
        f"📋 **Timesheet Summary — {target_date.strftime('%B %d, %Y')}**\n"
        f"• Entries: {stats['total_tasks']} | Total Hours: {stats['total_hours'] or 0}h | Completed: {stats['completed']}\n\n"
    )
    for t in qs.order_by('-hours_spent')[:10]:
        msg += f"• **{t.employee.get_full_name()}** — {t.project_name} ({t.hours_spent}h) [{t.get_status_display()}]\n"

    return _ok(msg, {'date': str(target_date), 'stats': stats})


def get_top_workers(data: dict, user) -> dict:
    """AI tool: who worked the most hours today/this week?"""
    if not TIMESHEETS_AVAILABLE:
        return _err("Timesheet module not available.")

    from datetime import date as dt_date
    from django.db.models import Sum, Count
    period = data.get('period', 'today')

    today = dt_date.today()
    if period == 'week':
        from datetime import timedelta
        start = today - timedelta(days=today.weekday())
        label = 'This Week'
        qs = DailyTaskUpdate.objects.filter(date__gte=start)
    else:
        qs = DailyTaskUpdate.objects.filter(date=today)
        label = 'Today'

    top = list(
        qs.values('employee__first_name', 'employee__last_name')
          .annotate(hrs=Sum('hours_spent'), tasks=Count('id'))
          .order_by('-hrs')[:10]
    )

    if not top:
        return _ok(f"No timesheet data for {label.lower()}.")

    msg = f"🏆 **Top Workers — {label}**\n"
    for i, r in enumerate(top, 1):
        msg += f"{i}. {r['employee__first_name']} {r['employee__last_name']} — {r['hrs']}h ({r['tasks']} tasks)\n"

    return _ok(msg, {'top_workers': top})


def get_active_projects(data: dict, user) -> dict:
    """AI tool: which projects are active today?"""
    if not TIMESHEETS_AVAILABLE:
        return _err("Timesheet module not available.")

    from datetime import date as dt_date
    from django.db.models import Sum, Count
    today = dt_date.today()

    projects = list(
        DailyTaskUpdate.objects.filter(date=today)
        .values('project_name')
        .annotate(hrs=Sum('hours_spent'), cnt=Count('id'))
        .order_by('-hrs')
    )

    if not projects:
        return _ok("No projects logged today.")

    msg = "🗂️ **Active Projects Today:**\n"
    for p in projects:
        msg += f"• **{p['project_name']}** — {p['hrs']}h across {p['cnt']} task(s)\n"

    return _ok(msg, {'projects': projects})


def _get_role_str(user):
    try:
        return user.profile.role
    except Exception:
        return 'admin' if user.is_superuser else 'employee'


# ── NEW AGENT TOOLS (v2) ────────────────────────────────────────────────────────
# These tools are called by the executor.  They follow the same _ok/_err contract.

def send_timesheet_reminders(data: dict, user) -> dict:
    """
    Scan for employees who haven't logged a timesheet today
    and send them a notification reminder.
    Admin / Supervisor only.
    """
    if _role(user) == 'employee':
        return _err("Permission denied. Only Admin or Supervisor can send reminders.")

    from datetime import date as dt_date
    from apps.employees.models import Employee
    from apps.notifications.utils import create_notification

    today = dt_date.today()
    all_employees = Employee.objects.filter(is_active=True).select_related('user')

    # Supervisor scope
    if _role(user) == 'supervisor':
        try:
            sup = user.employee_profile
            all_employees = all_employees.filter(supervisor=sup)
        except Exception:
            pass

    missing_ids = []
    if TIMESHEETS_AVAILABLE:
        logged_today = set(
            DailyTaskUpdate.objects.filter(date=today)
            .values_list('employee_id', flat=True)
        )
        missing = [e for e in all_employees if e.pk not in logged_today and e.user]
    else:
        missing = [e for e in all_employees if e.user]

    sent = 0
    for emp in missing:
        create_notification(
            user=emp.user,
            title='Timesheet Reminder',
            message=f"Hi {emp.first_name}, please log your timesheet for today ({today.strftime('%d %b %Y')}).",
            notif_type='general',
            action_url='/timesheets/log/',
            action_label='Log Timesheet',
        )
        sent += 1

    if sent == 0:
        return _ok("✅ All employees have already logged timesheets today.")

    return _ok(
        f"🔔 Sent timesheet reminders to **{sent}** employee(s) who haven't logged today.",
        {'reminders_sent': sent},
    )


def create_notification_tool(data: dict, user) -> dict:
    """
    Send a notification to a specific user by name, or broadcast.
    """
    from apps.notifications.utils import create_notification
    from django.contrib.auth.models import User as DjangoUser

    recipient_name = data.get('recipient_name', '')
    message_text = data.get('message', '')
    action_url = data.get('action_url', '/')
    title = data.get('title', 'HRMS Notification')

    if not message_text:
        return _err("Notification message is required.")

    if recipient_name:
        target_users = DjangoUser.objects.filter(
            Q(first_name__icontains=recipient_name) |
            Q(last_name__icontains=recipient_name) |
            Q(username__icontains=recipient_name)
        )
        if not target_users.exists():
            return _err(f"User **{recipient_name}** not found.")
        for u in target_users:
            create_notification(
                user=u, title=title, message=message_text,
                notif_type='general', action_url=action_url,
            )
        names = ', '.join(u.get_full_name() or u.username for u in target_users)
        return _ok(f"✅ Notification sent to **{names}**.", {'sent_to': names})

    # No recipient → notify the requesting user
    create_notification(
        user=user, title=title, message=message_text,
        notif_type='general', action_url=action_url,
    )
    return _ok("✅ Notification sent.", {})


def semantic_search(data: dict, user) -> dict:
    """
    Fast keyword-based search across employees, tasks, and documents.
    """
    query = data.get('query', '').strip()
    if not query:
        return _err("Please provide a search query.")

    results = []
    role = _role(user)

    # ── Employees ────────────────────────────────────────────────────────────
    emp_qs = Employee.objects.filter(
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(employee_id__icontains=query) |
        Q(employee_email__icontains=query) |
        Q(department__name__icontains=query)
    ).select_related('department')[:5]

    if role == 'employee':
        try:
            emp_qs = emp_qs.filter(pk=user.employee_profile.pk)
        except Exception:
            emp_qs = Employee.objects.none()

    for emp in emp_qs:
        results.append({
            'type': 'employee',
            'title': emp.get_full_name(),
            'detail': f"{emp.employee_id} • {emp.department or 'No Dept'}",
            'url': f"/employees/profile/{emp.pk}/",
        })

    # ── Tasks ─────────────────────────────────────────────────────────────────
    if TASKS_AVAILABLE:
        task_qs = Task.objects.filter(
            Q(title__icontains=query) |
            Q(ticket_number__icontains=query) |
            Q(description__icontains=query)
        ).select_related('state', 'assigned_to')[:5]

        if role == 'employee':
            task_qs = task_qs.filter(Q(owner=user) | Q(assigned_to=user))

        for t in task_qs:
            assignee = t.assigned_to.get_full_name() if t.assigned_to else 'Unassigned'
            results.append({
                'type': 'task',
                'title': f"{t.ticket_number} — {t.title}",
                'detail': f"{t.state} • {assignee}",
                'url': f"/tasks/{t.pk}/",
            })

    if not results:
        return _ok(f"🔍 No results found for **\"{query}\"**.")

    msg = f"🔍 **Search results for \"{query}\"** ({len(results)} found):\n"
    for r in results:
        icon = {'employee': '👤', 'task': '📋', 'document': '📄'}.get(r['type'], '•')
        msg += f"{icon} **{r['title']}** — {r['detail']}\n"

    return _ok(msg, {'results': results, 'count': len(results)})


def assign_supervisor_tool(data: dict, user) -> dict:
    """Assign a supervisor to one or more employees."""
    if _role(user) not in ('admin', 'supervisor') and not user.is_superuser:
        return _err("Permission denied. Admin or Supervisor only.")

    supervisor_name = data.get('supervisor', '')
    employee_ids = data.get('employee_ids', [])

    if not supervisor_name:
        return _err("Supervisor name is required.")

    sup_emp = Employee.objects.filter(
        Q(first_name__icontains=supervisor_name) |
        Q(last_name__icontains=supervisor_name)
    ).first()

    if not sup_emp:
        return _err(f"Supervisor **{supervisor_name}** not found.")

    if not employee_ids:
        return _err("No employee IDs provided.")

    updated = Employee.objects.filter(pk__in=employee_ids).update(supervisor=sup_emp)
    return _ok(
        f"✅ Assigned **{sup_emp.get_full_name()}** as supervisor to **{updated}** employee(s).",
        {'supervisor': sup_emp.get_full_name(), 'updated': updated},
    )


def assign_department_tool(data: dict, user) -> dict:
    """Move an employee to a different department."""
    if _role(user) not in ('admin',) and not user.is_superuser:
        return _err("Permission denied. Admin only.")

    emp_name = data.get('name', '')
    dept_name = data.get('department', '')

    if not emp_name or not dept_name:
        return _err("Employee name and department name are required.")

    emp = Employee.objects.filter(
        Q(first_name__icontains=emp_name) | Q(last_name__icontains=emp_name)
    ).first()
    if not emp:
        return _err(f"Employee **{emp_name}** not found.")

    from apps.ai_audit.utils import log_ai_action
    dept = Employee._meta.get_field  # just resolve below
    from apps.employees.models import Department
    dept = Department.objects.filter(name__icontains=dept_name).first()
    if not dept:
        dept = Department.objects.create(name=dept_name.title())

    prev = {'department': str(emp.department)}
    emp.department = dept
    emp.save(update_fields=['department'])
    log_ai_action(
        action_type='update', model_name='Employee', object_id=emp.pk,
        previous_state=prev, new_state={'department': str(dept)},
        user=user, object_repr=str(emp),
    )
    return _ok(f"✅ **{emp.get_full_name()}** moved to **{dept.name}** department.", {})


# ── Update router with new tools ──────────────────────────────────────────────
_ORIGINAL_ROUTE = route_intent.__wrapped__ if hasattr(route_intent, '__wrapped__') else None


def _extended_router(intent_data: dict, user) -> dict:
    """
    Extends route_intent with new v2 tools.
    Called by agent executor for new tool names.
    """
    intent = intent_data.get('intent', 'unknown')
    data = intent_data.get('data', {})

    new_tools = {
        'send_timesheet_reminders': lambda: send_timesheet_reminders(data, user),
        'create_notification':      lambda: create_notification_tool(data, user),
        'semantic_search':          lambda: semantic_search(data, user),
        'assign_supervisor':        lambda: assign_supervisor_tool(data, user),
        'assign_department':        lambda: assign_department_tool(data, user),
    }

    if intent in new_tools:
        try:
            return new_tools[intent]()
        except Exception as e:
            return _err(f"Tool error ({intent}): {str(e)}")

    # Delegate to original router for all existing tools
    return route_intent(intent_data, user)
