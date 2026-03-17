from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Avg, Count

from apps.employees.models import Employee
from .models import PerformanceReview
from .forms import ReviewCreateForm, ReviewFilterForm


def _get_role(user):
    try:
        return user.profile.role
    except Exception:
        return 'admin' if user.is_superuser else 'employee'


def _get_employee(user):
    try:
        return Employee.objects.get(user=user)
    except Employee.DoesNotExist:
        return None


# ── My Reviews (Employee) ─────────────────────────────────────────────────────

@login_required
def my_reviews(request):
    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile found.')
        return redirect('dashboard:home')

    reviews = PerformanceReview.objects.filter(
        employee=employee, is_published=True
    ).order_by('-period_end')

    return render(request, 'performance_reviews/my_reviews.html', {
        'reviews': reviews, 'employee': employee
    })


# ── Review List (Supervisor / Admin) ─────────────────────────────────────────

@login_required
def review_list(request):
    role   = _get_role(request.user)
    my_emp = _get_employee(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    form = ReviewFilterForm(request.GET or None)
    if role == 'supervisor' and my_emp:
        qs = PerformanceReview.objects.filter(
            employee__supervisor=my_emp
        ).select_related('employee', 'reviewer')
    else:
        qs = PerformanceReview.objects.all().select_related('employee', 'reviewer')

    if form.is_valid():
        if form.cleaned_data.get('employee'):
            qs = qs.filter(employee=form.cleaned_data['employee'])
        if form.cleaned_data.get('period_type'):
            qs = qs.filter(period_type=form.cleaned_data['period_type'])

    return render(request, 'performance_reviews/review_list.html', {
        'reviews': qs.order_by('-period_end'),
        'form':    form,
        'role':    role,
    })


# ── Create Review ─────────────────────────────────────────────────────────────

@login_required
def create_review(request):
    role   = _get_role(request.user)
    my_emp = _get_employee(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = ReviewCreateForm(request.POST, reviewer=my_emp)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = my_emp
            review.compute_scores()
            review.save()
            # Notify employee if published
            if review.is_published and review.employee.user:
                try:
                    from apps.notifications.utils import create_notification
                    create_notification(
                        user=review.employee.user,
                        title='New Performance Review',
                        message=f'Your performance review for {review.period_start} – {review.period_end} '
                                f'is now available. Overall score: {review.overall_score}',
                        notif_type='review_created',
                        related_id=review.pk,
                        action_url='/performance/my/'
                    )
                except Exception:
                    pass
            messages.success(request, 'Performance review created.')
            return redirect('performance_reviews:list')
    else:
        form = ReviewCreateForm(reviewer=my_emp)

    return render(request, 'performance_reviews/review_form.html', {
        'form': form, 'is_edit': False
    })


# ── Edit Review ───────────────────────────────────────────────────────────────

@login_required
def edit_review(request, pk):
    role   = _get_role(request.user)
    my_emp = _get_employee(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    review = get_object_or_404(PerformanceReview, pk=pk)

    if request.method == 'POST':
        form = ReviewCreateForm(request.POST, instance=review, reviewer=my_emp)
        if form.is_valid():
            r = form.save(commit=False)
            r.compute_scores()
            r.save()
            messages.success(request, 'Review updated.')
            return redirect('performance_reviews:list')
    else:
        form = ReviewCreateForm(instance=review, reviewer=my_emp)

    return render(request, 'performance_reviews/review_form.html', {
        'form': form, 'is_edit': True, 'review': review
    })


# ── Review Detail ─────────────────────────────────────────────────────────────

@login_required
def review_detail(request, pk):
    review = get_object_or_404(PerformanceReview, pk=pk)
    role   = _get_role(request.user)
    my_emp = _get_employee(request.user)

    # Access: admin/supervisor sees all; employee sees only their own published
    if role == 'employee':
        if review.employee != my_emp or not review.is_published:
            messages.error(request, 'Access denied.')
            return redirect('performance_reviews:my_reviews')

    score_metrics = [
        ('Task Completion', float(review.task_completion_score), '#2563eb'),
        ('Attendance', float(review.attendance_score), '#16a34a'),
        ('Efficiency', float(review.efficiency_score), '#f59e0b'),
    ]
    return render(request, 'performance_reviews/review_detail.html', {
        'review': review, 'role': role, 'score_metrics': score_metrics
    })


# ── Excel Export ──────────────────────────────────────────────────────────────

@login_required
def export_excel(request, pk):
    review = get_object_or_404(PerformanceReview, pk=pk)
    role   = _get_role(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        return HttpResponse('openpyxl not installed.', status=500)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Performance Review'

    hdr_fill = PatternFill(start_color='1E293B', end_color='1E293B', fill_type='solid')
    hdr_font = Font(bold=True, color='FFFFFF', size=11)

    def hrow(row_data, col_start=1):
        for i, val in enumerate(row_data, col_start):
            c = ws.cell(row=ws.max_row + 1 if i == col_start else ws.max_row, column=i, value=val)
            c.font = hdr_font
            c.fill = hdr_fill
            c.alignment = Alignment(horizontal='center')

    emp = review.employee
    ws.append(['PERFORMANCE REVIEW REPORT'])
    ws['A1'].font = Font(bold=True, size=14)
    ws.append([])
    ws.append(['Employee', emp.get_full_name(), 'ID', emp.employee_id])
    ws.append(['Department', str(emp.department or ''), 'Role', emp.role or ''])
    ws.append(['Period', f"{review.period_start} to {review.period_end}",
               'Type', review.get_period_type_display()])
    ws.append(['Reviewer', review.reviewer.get_full_name() if review.reviewer else ''])
    ws.append([])

    headers = ['Metric', 'Value']
    ws.append(headers)
    for cell in ws[ws.max_row]:
        cell.font = hdr_font
        cell.fill = hdr_fill

    rows = [
        ('Tasks Assigned',       review.total_tasks_assigned),
        ('Tasks Completed',      review.total_tasks_completed),
        ('Task Completion %',    f'{review.task_completion_score}%'),
        ('Hours Worked',         f'{review.total_hours_worked}h'),
        ('Attendance Days',      review.attendance_days),
        ('Attendance Score',     f'{review.attendance_score}%'),
        ('Efficiency Score',     f'{review.efficiency_score}'),
        ('Supervisor Rating',    f'{review.supervisor_rating}/10'),
        ('Overall Score',        f'{review.overall_score}'),
        ('Grade',                review.overall_grade[0]),
        ('Strengths',            review.strengths),
        ('Improvements',         review.improvements),
        ('Comments',             review.comments),
    ]
    for r in rows:
        ws.append(list(r))

    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 40

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = (
        f'attachment; filename="review_{emp.employee_id}_{review.period_start}.xlsx"')
    wb.save(response)
    return response
