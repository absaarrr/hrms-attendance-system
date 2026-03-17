from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum, Count
from datetime import date

from apps.employees.models import Employee
from .models import LeaveType, LeaveAllocation, LeaveRequest
from .forms import LeaveRequestForm, LeaveTypeForm, LeaveAllocationForm, BulkAllocationForm, LeaveReviewForm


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


def _notify_leave(leave_request, action):
    """Fire a notification after leave action."""
    try:
        from apps.notifications.utils import create_notification
        emp = leave_request.employee
        if action == 'applied':
            # Notify supervisors + admins
            from django.contrib.auth.models import User
            supervisors = User.objects.filter(profile__role__in=['admin', 'supervisor'])
            for u in supervisors:
                create_notification(
                    user=u,
                    title=f'Leave Request: {emp.get_full_name()}',
                    message=f'{emp.get_full_name()} applied for {leave_request.leave_type} '
                            f'({leave_request.start_date} – {leave_request.end_date})',
                    notif_type='leave_request',
                    related_id=leave_request.pk,
                    action_url=f'/leaves/review/{leave_request.pk}/'
                )
        elif action in ('approved', 'rejected'):
            if emp.user:
                create_notification(
                    user=emp.user,
                    title=f'Leave {action.title()}: {leave_request.leave_type}',
                    message=f'Your leave request from {leave_request.start_date} to '
                            f'{leave_request.end_date} has been {action}.',
                    notif_type=f'leave_{action}',
                    related_id=leave_request.pk,
                    action_url='/leaves/'
                )
    except Exception:
        pass


# ── Employee: Dashboard ───────────────────────────────────────────────────────

@login_required
def leave_dashboard(request):
    employee = _get_employee(request.user)
    role     = _get_role(request.user)
    today    = date.today()

    if not employee:
        messages.error(request, 'No employee profile found.')
        return redirect('dashboard:home')

    year = int(request.GET.get('year', today.year))

    # My allocations + usage
    allocations = LeaveAllocation.objects.filter(
        employee=employee, year=year
    ).select_related('leave_type')

    # My requests
    my_requests = LeaveRequest.objects.filter(employee=employee).order_by('-created_at')[:20]

    # Summary
    pending_count  = LeaveRequest.objects.filter(employee=employee, status='pending').count()
    approved_count = LeaveRequest.objects.filter(employee=employee, status='approved',
                                                  start_date__year=year).count()

    # Pending approvals for supervisor/admin
    pending_approvals = None
    if role in ('admin', 'supervisor'):
        if role == 'supervisor' and employee:
            pending_approvals = LeaveRequest.objects.filter(
                status='pending',
                employee__supervisor=employee
            ).select_related('employee', 'leave_type').order_by('-created_at')
        else:
            pending_approvals = LeaveRequest.objects.filter(
                status='pending'
            ).select_related('employee', 'leave_type').order_by('-created_at')

    return render(request, 'leave_management/dashboard.html', {
        'allocations':      allocations,
        'my_requests':      my_requests,
        'pending_count':    pending_count,
        'approved_count':   approved_count,
        'pending_approvals':pending_approvals,
        'year':             year,
        'today':            today,
        'role':             role,
        'employee':         employee,
    })


@login_required
def apply_leave(request):
    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile found.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = employee
            leave.save()
            _notify_leave(leave, 'applied')
            messages.success(request, 'Leave request submitted successfully.')
            return redirect('leave_management:dashboard')
    else:
        form = LeaveRequestForm()

    # Balance info
    today = date.today()
    allocations = LeaveAllocation.objects.filter(
        employee=employee, year=today.year
    ).select_related('leave_type')

    return render(request, 'leave_management/apply_leave.html', {
        'form': form, 'allocations': allocations
    })


@login_required
def my_leaves(request):
    employee = _get_employee(request.user)
    if not employee:
        return redirect('dashboard:home')

    qs = LeaveRequest.objects.filter(employee=employee).select_related('leave_type', 'reviewed_by')

    status_filter = request.GET.get('status', '')
    if status_filter:
        qs = qs.filter(status=status_filter)

    return render(request, 'leave_management/my_leaves.html', {
        'requests': qs,
        'status_filter': status_filter,
        'employee': employee,
        'request_choices': LeaveRequest.STATUS_CHOICES,
    })


@login_required
def cancel_leave(request, pk):
    employee = _get_employee(request.user)
    leave = get_object_or_404(LeaveRequest, pk=pk, employee=employee)
    if leave.status == 'pending':
        leave.status = 'cancelled'
        leave.save()
        messages.success(request, 'Leave request cancelled.')
    else:
        messages.error(request, 'Only pending requests can be cancelled.')
    return redirect('leave_management:my_leaves')


# ── Supervisor / Admin: Review ────────────────────────────────────────────────

@login_required
def leave_requests_list(request):
    role     = _get_role(request.user)
    employee = _get_employee(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('leave_management:dashboard')

    if role == 'supervisor' and employee:
        qs = LeaveRequest.objects.filter(
            employee__supervisor=employee
        ).select_related('employee', 'leave_type', 'reviewed_by')
    else:
        qs = LeaveRequest.objects.all().select_related('employee', 'leave_type', 'reviewed_by')

    status_filter = request.GET.get('status', 'pending')
    if status_filter:
        qs = qs.filter(status=status_filter)

    return render(request, 'leave_management/requests_list.html', {
        'requests':      qs.order_by('-created_at'),
        'status_filter': status_filter,
        'role':          role,
        'statuses':      LeaveRequest.STATUS_CHOICES,
    })


@login_required
def review_leave(request, pk):
    role     = _get_role(request.user)
    my_emp   = _get_employee(request.user)
    if role not in ('admin', 'supervisor') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('leave_management:dashboard')

    leave = get_object_or_404(LeaveRequest, pk=pk)

    if request.method == 'POST':
        form = LeaveReviewForm(request.POST)
        if form.is_valid():
            action      = form.cleaned_data['action']
            review_note = form.cleaned_data['review_note']
            leave.status      = action
            leave.reviewed_by = my_emp
            leave.reviewed_at = timezone.now()
            leave.review_note = review_note
            leave.save()
            _notify_leave(leave, action)
            messages.success(request, f'Leave request {action}.')
            return redirect('leave_management:requests_list')
    else:
        form = LeaveReviewForm()

    return render(request, 'leave_management/review_leave.html', {
        'leave': leave, 'form': form
    })


# ── Admin: Leave Types ────────────────────────────────────────────────────────

@login_required
def leave_types(request):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('leave_management:dashboard')

    types = LeaveType.objects.all()
    return render(request, 'leave_management/leave_types.html', {'types': types})


@login_required
def leave_type_form(request, pk=None):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('leave_management:dashboard')

    instance = get_object_or_404(LeaveType, pk=pk) if pk else None
    if request.method == 'POST':
        form = LeaveTypeForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Leave type saved.')
            return redirect('leave_management:leave_types')
    else:
        form = LeaveTypeForm(instance=instance)

    return render(request, 'leave_management/leave_type_form.html', {'form': form, 'instance': instance})


# ── Admin: Allocations ────────────────────────────────────────────────────────

@login_required
def allocations(request):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('leave_management:dashboard')

    year = int(request.GET.get('year', date.today().year))
    alloc_qs = LeaveAllocation.objects.filter(year=year).select_related('employee', 'leave_type')

    return render(request, 'leave_management/allocations.html', {
        'allocations': alloc_qs,
        'year': year,
    })


@login_required
def allocation_form(request, pk=None):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('leave_management:dashboard')

    instance = get_object_or_404(LeaveAllocation, pk=pk) if pk else None
    if request.method == 'POST':
        form = LeaveAllocationForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Allocation saved.')
            return redirect('leave_management:allocations')
    else:
        form = LeaveAllocationForm(instance=instance)

    return render(request, 'leave_management/allocation_form.html', {
        'form': form, 'instance': instance
    })


@login_required
def bulk_allocate(request):
    """Allocate the same leave days to ALL active employees at once."""
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('leave_management:dashboard')

    if request.method == 'POST':
        form = BulkAllocationForm(request.POST)
        if form.is_valid():
            leave_type     = form.cleaned_data['leave_type']
            year           = form.cleaned_data['year']
            allocated_days = form.cleaned_data['allocated_days']
            employees = Employee.objects.filter(is_active=True)
            created = updated = 0
            for emp in employees:
                obj, was_created = LeaveAllocation.objects.update_or_create(
                    employee=emp, leave_type=leave_type, year=year,
                    defaults={'allocated_days': allocated_days}
                )
                if was_created:
                    created += 1
                else:
                    updated += 1
            messages.success(request,
                f'Bulk allocation done: {created} created, {updated} updated for {employees.count()} employees.')
            return redirect('leave_management:allocations')
    else:
        form = BulkAllocationForm(initial={'year': date.today().year})

    return render(request, 'leave_management/bulk_allocate.html', {'form': form})
