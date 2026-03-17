"""
HR Analytics Report Engine.
Generates CSV, Excel, and PNG charts saved to media/ai_reports/.
"""
import os
import io
import logging
from datetime import date, timedelta
from pathlib import Path

from django.conf import settings
from django.db.models import Count, Avg, Q

logger = logging.getLogger(__name__)

REPORTS_DIR = Path(settings.MEDIA_ROOT) / 'ai_reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# ─── Optional library imports ──────────────────────────────────────────────────
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logger.warning("pandas not installed. Excel/CSV exports will be limited.")

try:
    import matplotlib
    matplotlib.use('Agg')   # non-interactive backend
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    logger.warning("matplotlib not installed. Charts will not be generated.")


# ─── Public entry point ────────────────────────────────────────────────────────

def generate_report(data: dict, user) -> dict:
    """Called by tools.py trigger_report()."""
    report_type = data.get('report_type', 'attendance')
    period = data.get('period', 'monthly')

    generators = {
        'attendance':       generate_attendance_report,
        'workload':         generate_employee_workload_report,
        'department':       generate_department_report,
        'task_completion':  generate_task_completion_report,
    }
    fn = generators.get(report_type, generate_attendance_report)
    return fn(period, user)


# ─── Attendance Report ─────────────────────────────────────────────────────────

def generate_attendance_report(period: str = 'monthly', user=None) -> dict:
    from apps.employees.models import Employee
    from apps.attendance.models import Attendance
    from apps.ai_audit.utils import log_ai_action

    today = date.today()
    start = _period_start(period, today)
    period_label = _period_label(period, today)

    qs = Attendance.objects.select_related('employee__department').filter(
        date__gte=start, date__lte=today
    )

    # Apply role-based filtering
    if user:
        role = _get_role(user)
        if role == 'employee':
            try:
                qs = qs.filter(employee=user.employee_profile)
            except Exception:
                pass
        elif role == 'supervisor':
            try:
                qs = qs.filter(employee__supervisor=user.employee_profile)
            except Exception:
                pass

    records = list(qs.values(
        'employee__first_name', 'employee__last_name',
        'employee__employee_id', 'employee__department__name',
        'date', 'status', 'working_hours',
    ))

    if not records:
        return {'success': True, 'message': f"No attendance records found for {period_label}.", 'data': {}, 'action_logged': False}

    # ── Build stats ──
    total = len(records)
    present = sum(1 for r in records if r['status'] in ('present', 'approved'))
    absent = sum(1 for r in records if r['status'] == 'absent')
    on_leave = sum(1 for r in records if r['status'] == 'leave')
    pct = round(present / total * 100, 1) if total else 0

    # Per-employee summary
    emp_stats = {}
    for r in records:
        key = f"{r['employee__first_name']} {r['employee__last_name']}"
        if key not in emp_stats:
            emp_stats[key] = {'present': 0, 'absent': 0, 'leave': 0, 'total': 0,
                               'dept': r['employee__department__name'] or 'N/A',
                               'emp_id': r['employee__employee_id']}
        emp_stats[key]['total'] += 1
        if r['status'] in ('present', 'approved'):
            emp_stats[key]['present'] += 1
        elif r['status'] == 'absent':
            emp_stats[key]['absent'] += 1
        elif r['status'] == 'leave':
            emp_stats[key]['leave'] += 1

    # Low attendance employees (< 80%)
    low_attendance = [
        name for name, s in emp_stats.items()
        if s['total'] > 0 and (s['present'] / s['total']) < 0.8
    ]

    # ── Files ──
    slug = f"attendance_{period}_{today.strftime('%Y%m%d')}"
    csv_path = excel_path = graph_path = None

    if PANDAS_AVAILABLE:
        df = pd.DataFrame(records)
        df.columns = [c.replace('employee__', '').replace('__', '_') for c in df.columns]

        csv_path = REPORTS_DIR / f"{slug}.csv"
        df.to_csv(csv_path, index=False)

        try:
            excel_path = REPORTS_DIR / f"{slug}.xlsx"
            df.to_excel(excel_path, index=False, engine='openpyxl')
        except Exception as e:
            logger.warning(f"Excel export failed: {e}")
            excel_path = None

    if MATPLOTLIB_AVAILABLE:
        graph_path = _attendance_bar_chart(emp_stats, period_label, slug)

    # ── Save AIReport record ──
    try:
        from apps.ai_assistant.models import AIReport
        report = AIReport.objects.create(
            generated_by=user,
            report_type='attendance',
            title=f'Attendance Report — {period_label}',
            period_label=period_label,
            summary=f"Total: {total} | Present: {present} ({pct}%) | Absent: {absent} | Leave: {on_leave}",
        )
        if csv_path and csv_path.exists():
            report.csv_file.name = f'ai_reports/{csv_path.name}'
        if excel_path and excel_path.exists():
            report.excel_file.name = f'ai_reports/{excel_path.name}'
        if graph_path and graph_path.exists():
            report.graph_file.name = f'ai_reports/{graph_path.name}'
        report.save()
    except Exception as e:
        logger.warning(f"Could not save AIReport: {e}")

    if user:
        log_ai_action('report', 'Attendance', user=user, object_repr=f'Attendance Report {period_label}')

    # ── Build insights ──
    insights = [f"📊 Attendance rate: **{pct}%** for {period_label}"]
    if low_attendance:
        insights.append(f"⚠️ **{len(low_attendance)}** employee(s) have attendance below 80%: {', '.join(low_attendance[:3])}")

    # Dept with best attendance
    dept_present = {}
    for r in records:
        dept = r['employee__department__name'] or 'N/A'
        if dept not in dept_present:
            dept_present[dept] = {'present': 0, 'total': 0}
        dept_present[dept]['total'] += 1
        if r['status'] in ('present', 'approved'):
            dept_present[dept]['present'] += 1
    if dept_present:
        best_dept = max(dept_present, key=lambda d: dept_present[d]['present'] / max(dept_present[d]['total'], 1))
        insights.append(f"🏆 **{best_dept}** department has highest attendance.")

    message = (
        f"📋 **Attendance Report — {period_label}**\n"
        f"• Total Records: {total}\n"
        f"• Present/Approved: {present} ({pct}%)\n"
        f"• Absent: {absent}\n"
        f"• On Leave: {on_leave}\n\n"
        "**Insights:**\n" + "\n".join(insights)
    )

    download_links = {}
    base = getattr(settings, 'MEDIA_URL', '/media/')
    if csv_path and csv_path.exists():
        download_links['csv'] = f"{base}ai_reports/{csv_path.name}"
    if excel_path and excel_path.exists():
        download_links['excel'] = f"{base}ai_reports/{excel_path.name}"
    if graph_path and graph_path.exists():
        download_links['graph'] = f"{base}ai_reports/{graph_path.name}"

    if download_links:
        message += "\n\n📥 **Downloads:**"
        if 'csv' in download_links:
            message += f"\n• [Download CSV]({download_links['csv']})"
        if 'excel' in download_links:
            message += f"\n• [Download Excel]({download_links['excel']})"
        if 'graph' in download_links:
            message += f"\n• [View Chart]({download_links['graph']})"

    return {
        'success': True,
        'message': message,
        'data': {
            'report_type': 'attendance',
            'total': total, 'present': present, 'absent': absent, 'leave': on_leave,
            'download_links': download_links,
            'insights': insights,
            'graph_url': download_links.get('graph', ''),
        },
        'action_logged': True,
    }


# ─── Workload Report ───────────────────────────────────────────────────────────

def generate_employee_workload_report(period: str = 'monthly', user=None) -> dict:
    from apps.ai_audit.utils import log_ai_action

    try:
        from apps.tasks.models import Task
    except ImportError:
        return {'success': False, 'message': 'Tasks module not available.', 'data': {}, 'action_logged': False}

    from django.contrib.auth.models import User as DjangoUser

    today = date.today()
    period_label = _period_label(period, today)
    start = _period_start(period, today)

    workload = (
        DjangoUser.objects.filter(assigned_tasks__is_active=True)
        .annotate(
            total_tasks=Count('assigned_tasks'),
            open_tasks=Count('assigned_tasks', filter=Q(assigned_tasks__state__is_closed=False)),
            closed_tasks=Count('assigned_tasks', filter=Q(assigned_tasks__state__is_closed=True)),
        )
        .filter(total_tasks__gt=0)
        .order_by('-open_tasks')
    )

    if not workload.exists():
        return {'success': True, 'message': 'No task assignments found.', 'data': {}, 'action_logged': False}

    data_rows = [
        {
            'Employee': u.get_full_name() or u.username,
            'Total Tasks': u.total_tasks,
            'Open Tasks': u.open_tasks,
            'Closed Tasks': u.closed_tasks,
        }
        for u in workload
    ]

    slug = f"workload_{period}_{today.strftime('%Y%m%d')}"
    csv_path = excel_path = graph_path = None

    if PANDAS_AVAILABLE:
        df = pd.DataFrame(data_rows)
        csv_path = REPORTS_DIR / f"{slug}.csv"
        df.to_csv(csv_path, index=False)
        try:
            excel_path = REPORTS_DIR / f"{slug}.xlsx"
            df.to_excel(excel_path, index=False, engine='openpyxl')
        except Exception:
            pass

    if MATPLOTLIB_AVAILABLE:
        graph_path = _workload_pie_chart(data_rows, period_label, slug)

    if user:
        log_ai_action('report', 'Workload', user=user, object_repr=f'Workload Report {period_label}')

    busiest = data_rows[0]['Employee'] if data_rows else 'N/A'
    message = f"👷 **Workload Distribution — {period_label}**\n"
    for row in data_rows[:8]:
        bar = '█' * min(row['Open Tasks'], 12)
        message += f"• {row['Employee']}: {bar} ({row['Open Tasks']} open / {row['Total Tasks']} total)\n"
    message += f"\n💡 **{busiest}** has the highest workload."

    base = getattr(settings, 'MEDIA_URL', '/media/')
    download_links = {}
    if csv_path and csv_path.exists():
        download_links['csv'] = f"{base}ai_reports/{csv_path.name}"
    if excel_path and excel_path.exists():
        download_links['excel'] = f"{base}ai_reports/{excel_path.name}"
    if graph_path and graph_path.exists():
        download_links['graph'] = f"{base}ai_reports/{graph_path.name}"

    if download_links:
        message += "\n\n📥 **Downloads:**"
        for k, v in download_links.items():
            message += f"\n• [Download {k.upper()}]({v})"

    return {
        'success': True, 'message': message,
        'data': {'report_type': 'workload', 'rows': data_rows, 'download_links': download_links,
                 'graph_url': download_links.get('graph', '')},
        'action_logged': True,
    }


# ─── Department Report ─────────────────────────────────────────────────────────

def generate_department_report(period: str = 'monthly', user=None) -> dict:
    from apps.employees.models import Department
    from apps.attendance.models import Attendance
    from apps.ai_audit.utils import log_ai_action

    today = date.today()
    period_label = _period_label(period, today)
    start = _period_start(period, today)

    depts = Department.objects.annotate(
        emp_count=Count('employees', filter=Q(employees__is_active=True))
    ).order_by('-emp_count')

    rows = []
    for d in depts:
        att = Attendance.objects.filter(
            employee__department=d, date__gte=start, date__lte=today
        )
        total = att.count()
        present = att.filter(status__in=['present', 'approved']).count()
        att_rate = round(present / total * 100, 1) if total > 0 else 0
        rows.append({'Department': d.name, 'Employees': d.emp_count, 'Attendance Rate %': att_rate})

    if not rows:
        return {'success': True, 'message': 'No department data found.', 'data': {}, 'action_logged': False}

    slug = f"department_{period}_{today.strftime('%Y%m%d')}"
    csv_path = excel_path = graph_path = None

    if PANDAS_AVAILABLE:
        df = pd.DataFrame(rows)
        csv_path = REPORTS_DIR / f"{slug}.csv"
        df.to_csv(csv_path, index=False)
        try:
            excel_path = REPORTS_DIR / f"{slug}.xlsx"
            df.to_excel(excel_path, index=False, engine='openpyxl')
        except Exception:
            pass

    if MATPLOTLIB_AVAILABLE:
        graph_path = _dept_bar_chart(rows, period_label, slug)

    if user:
        log_ai_action('report', 'Department', user=user, object_repr=f'Department Report {period_label}')

    message = f"🏢 **Department Report — {period_label}**\n"
    for row in rows:
        message += f"• {row['Department']}: {row['Employees']} employees | {row['Attendance Rate %']}% attendance\n"

    base = getattr(settings, 'MEDIA_URL', '/media/')
    download_links = {}
    if csv_path and csv_path.exists():
        download_links['csv'] = f"{base}ai_reports/{csv_path.name}"
    if excel_path and excel_path.exists():
        download_links['excel'] = f"{base}ai_reports/{excel_path.name}"
    if graph_path and graph_path.exists():
        download_links['graph'] = f"{base}ai_reports/{graph_path.name}"
    if download_links:
        message += "\n\n📥 **Downloads:**"
        for k, v in download_links.items():
            message += f"\n• [Download {k.upper()}]({v})"

    return {'success': True, 'message': message, 'data': {'rows': rows, 'download_links': download_links, 'graph_url': download_links.get('graph', '')}, 'action_logged': True}


# ─── Task Completion Report ────────────────────────────────────────────────────

def generate_task_completion_report(period: str = 'monthly', user=None) -> dict:
    from apps.ai_audit.utils import log_ai_action

    try:
        from apps.tasks.models import Task
    except ImportError:
        return {'success': False, 'message': 'Tasks module not available.', 'data': {}, 'action_logged': False}

    today = date.today()
    period_label = _period_label(period, today)
    start = _period_start(period, today)

    tasks = Task.objects.filter(is_active=True, created_at__date__gte=start).select_related('state', 'assigned_to', 'priority')
    total = tasks.count()
    completed = tasks.filter(state__is_closed=True).count()
    open_tasks = tasks.filter(state__is_closed=False).count()
    completion_rate = round(completed / total * 100, 1) if total else 0

    rows = list(tasks.values(
        'ticket_number', 'title', 'state__name',
        'priority__name', 'assigned_to__first_name', 'assigned_to__last_name',
        'created_at', 'due_date',
    )[:100])

    slug = f"tasks_{period}_{today.strftime('%Y%m%d')}"
    csv_path = excel_path = graph_path = None

    if PANDAS_AVAILABLE and rows:
        df = pd.DataFrame(rows)
        csv_path = REPORTS_DIR / f"{slug}.csv"
        df.to_csv(csv_path, index=False)
        try:
            excel_path = REPORTS_DIR / f"{slug}.xlsx"
            df.to_excel(excel_path, index=False, engine='openpyxl')
        except Exception:
            pass

    if MATPLOTLIB_AVAILABLE and total > 0:
        graph_path = _task_pie_chart(completed, open_tasks, period_label, slug)

    if user:
        log_ai_action('report', 'Task', user=user, object_repr=f'Task Report {period_label}')

    message = (
        f"✅ **Task Completion Report — {period_label}**\n"
        f"• Total Tasks: {total}\n"
        f"• Completed: {completed} ({completion_rate}%)\n"
        f"• Open: {open_tasks}\n"
        f"• Completion Rate: **{completion_rate}%**"
    )
    base = getattr(settings, 'MEDIA_URL', '/media/')
    download_links = {}
    if csv_path and csv_path.exists():
        download_links['csv'] = f"{base}ai_reports/{csv_path.name}"
    if excel_path and excel_path.exists():
        download_links['excel'] = f"{base}ai_reports/{excel_path.name}"
    if graph_path and graph_path.exists():
        download_links['graph'] = f"{base}ai_reports/{graph_path.name}"
    if download_links:
        message += "\n\n📥 **Downloads:**"
        for k, v in download_links.items():
            message += f"\n• [Download {k.upper()}]({v})"

    return {'success': True, 'message': message, 'data': {'total': total, 'completed': completed, 'open': open_tasks, 'download_links': download_links, 'graph_url': download_links.get('graph', '')}, 'action_logged': True}


# ─── Chart helpers ─────────────────────────────────────────────────────────────

def _attendance_bar_chart(emp_stats: dict, period_label: str, slug: str):
    try:
        names = list(emp_stats.keys())[:12]
        present_vals = [emp_stats[n]['present'] for n in names]
        absent_vals = [emp_stats[n]['absent'] for n in names]

        fig, ax = plt.subplots(figsize=(max(10, len(names) * 0.8), 5))
        x = range(len(names))
        bars1 = ax.bar(x, present_vals, label='Present', color='#22c55e', width=0.4, align='center')
        bars2 = ax.bar([i + 0.4 for i in x], absent_vals, label='Absent', color='#ef4444', width=0.4, align='center')
        ax.set_xticks([i + 0.2 for i in x])
        ax.set_xticklabels([n.split()[-1] for n in names], rotation=30, ha='right', fontsize=8)
        ax.set_title(f'Attendance Report — {period_label}', fontsize=13, fontweight='bold')
        ax.set_ylabel('Days')
        ax.legend()
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        plt.tight_layout()

        path = REPORTS_DIR / f"{slug}.png"
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        return path
    except Exception as e:
        logger.warning(f"Chart generation failed: {e}")
        return None


def _workload_pie_chart(rows: list, period_label: str, slug: str):
    try:
        names = [r['Employee'].split()[-1] for r in rows[:8]]
        values = [r['Open Tasks'] for r in rows[:8]]

        fig, ax = plt.subplots(figsize=(7, 7))
        colors = ['#2563eb', '#7c3aed', '#db2777', '#ea580c', '#ca8a04', '#16a34a', '#0891b2', '#475569']
        wedges, texts, autotexts = ax.pie(
            values, labels=names, autopct='%1.1f%%',
            colors=colors[:len(names)], startangle=90,
            pctdistance=0.85,
        )
        for t in texts:
            t.set_fontsize(9)
        ax.set_title(f'Workload Distribution — {period_label}', fontsize=13, fontweight='bold')
        plt.tight_layout()

        path = REPORTS_DIR / f"{slug}.png"
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        return path
    except Exception as e:
        logger.warning(f"Pie chart failed: {e}")
        return None


def _dept_bar_chart(rows: list, period_label: str, slug: str):
    try:
        names = [r['Department'] for r in rows]
        counts = [r['Employees'] for r in rows]
        att_rates = [r['Attendance Rate %'] for r in rows]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        ax1.barh(names, counts, color='#2563eb')
        ax1.set_title('Employees per Department', fontweight='bold')
        ax1.set_xlabel('Count')
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)

        colors = ['#22c55e' if r >= 80 else '#f59e0b' if r >= 60 else '#ef4444' for r in att_rates]
        ax2.barh(names, att_rates, color=colors)
        ax2.set_title('Attendance Rate %', fontweight='bold')
        ax2.set_xlabel('Percentage')
        ax2.axvline(80, color='#475569', linestyle='--', alpha=0.5, label='80% target')
        ax2.legend(fontsize=8)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)

        fig.suptitle(f'Department Report — {period_label}', fontsize=13, fontweight='bold')
        plt.tight_layout()

        path = REPORTS_DIR / f"{slug}.png"
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        return path
    except Exception as e:
        logger.warning(f"Dept chart failed: {e}")
        return None


def _task_pie_chart(completed: int, open_tasks: int, period_label: str, slug: str):
    try:
        fig, ax = plt.subplots(figsize=(6, 6))
        sizes = [completed, open_tasks]
        labels = [f'Completed ({completed})', f'Open ({open_tasks})']
        colors = ['#22c55e', '#f59e0b']
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title(f'Task Completion — {period_label}', fontsize=13, fontweight='bold')
        plt.tight_layout()

        path = REPORTS_DIR / f"{slug}.png"
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        return path
    except Exception as e:
        logger.warning(f"Task pie chart failed: {e}")
        return None


# ─── Utilities ─────────────────────────────────────────────────────────────────

def _period_start(period: str, today: date) -> date:
    if period == 'today':
        return today
    elif period == 'weekly':
        return today - timedelta(days=7)
    elif period == 'yearly':
        return today.replace(month=1, day=1)
    else:  # monthly default
        return today.replace(day=1)


def _period_label(period: str, today: date) -> str:
    labels = {
        'today': today.strftime('%d %b %Y'),
        'weekly': f"Last 7 Days (ending {today:%d %b %Y})",
        'monthly': today.strftime('%B %Y'),
        'yearly': str(today.year),
    }
    return labels.get(period, period)


def _get_role(user) -> str:
    if user.is_superuser:
        return 'admin'
    try:
        return user.profile.role
    except Exception:
        return 'employee'
