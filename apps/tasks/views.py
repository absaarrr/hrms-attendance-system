from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from datetime import date, timedelta

from .models import (
    Task, TaskType, Priority, Severity, TaskState,
    TaskComment, TaskHistory
)
from .forms import (
    TaskForm, TaskCommentForm, TaskFilterForm,
    TaskTypeForm, PriorityForm, SeverityForm, TaskStateForm
)
from apps.accounts.models import UserProfile


# ─── Helpers ──────────────────────────────────────────────────────────────────

def get_user_role(user):
    if user.is_superuser:
        return 'admin'
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'employee'


def apply_task_filters(queryset, form):
    """Apply TaskFilterForm data to a queryset."""
    if not form.is_valid():
        return queryset
    cd = form.cleaned_data
    if cd.get('q'):
        queryset = queryset.filter(
            Q(title__icontains=cd['q']) |
            Q(ticket_number__icontains=cd['q']) |
            Q(description__icontains=cd['q'])
        )
    if cd.get('state'):
        queryset = queryset.filter(state=cd['state'])
    if cd.get('priority'):
        queryset = queryset.filter(priority=cd['priority'])
    if cd.get('task_type'):
        queryset = queryset.filter(task_type=cd['task_type'])
    if cd.get('assigned_to'):
        queryset = queryset.filter(assigned_to=cd['assigned_to'])
    if cd.get('date_from'):
        queryset = queryset.filter(created_at__date__gte=cd['date_from'])
    if cd.get('date_to'):
        queryset = queryset.filter(created_at__date__lte=cd['date_to'])
    return queryset


def record_history(task, changed_by, field_name, old_value, new_value):
    """Log a field change in TaskHistory."""
    if str(old_value) != str(new_value):
        TaskHistory.objects.create(
            task=task,
            changed_by=changed_by,
            field_name=field_name,
            old_value=str(old_value) if old_value else '',
            new_value=str(new_value) if new_value else '',
        )


# ─── Task CRUD ─────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    tasks = Task.objects.select_related(
        'task_type', 'priority', 'severity', 'state', 'owner', 'assigned_to'
    ).filter(is_active=True)

    filter_form = TaskFilterForm(request.GET or None)
    tasks = apply_task_filters(tasks, filter_form)

    # Summary counts
    total = tasks.count()
    open_count = tasks.filter(state__is_closed=False).count()
    closed_count = tasks.filter(state__is_closed=True).count()
    my_count = tasks.filter(
        Q(owner=request.user) | Q(assigned_to=request.user)
    ).count()

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'filter_form': filter_form,
        'total': total,
        'open_count': open_count,
        'closed_count': closed_count,
        'my_count': my_count,
        'role': get_user_role(request.user),
    })


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            messages.success(request, f'Task {task.ticket_number} created successfully!')
            return redirect('tasks:detail', pk=task.pk)
    else:
        # Pre-select first open state if available
        initial = {}
        open_state = TaskState.objects.filter(is_active=True, is_closed=False).first()
        if open_state:
            initial['state'] = open_state
        form = TaskForm(initial=initial)

    return render(request, 'tasks/task_create.html', {
        'form': form,
        'title': 'Create Task',
    })


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, is_active=True)
    comments = task.comments.select_related('author').all()
    history = task.history.select_related('changed_by').all()
    can_edit = task.can_edit(request.user)

    comment_form = TaskCommentForm()
    if request.method == 'POST':
        comment_form = TaskCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added.')
            return redirect('tasks:detail', pk=pk)

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'comments': comments,
        'history': history,
        'can_edit': can_edit,
        'comment_form': comment_form,
        'role': get_user_role(request.user),
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, is_active=True)

    # Permission check: only owner, assigned_to, or superuser
    if not task.can_edit(request.user):
        messages.error(
            request,
            'Permission denied. Only the task owner or assigned user can edit this task.'
        )
        return redirect('tasks:detail', pk=pk)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            # Capture old values for history before saving
            old = Task.objects.get(pk=pk)
            updated_task = form.save()

            # Record history for changed fields
            track_fields = [
                ('state', old.state, updated_task.state),
                ('priority', old.priority, updated_task.priority),
                ('severity', old.severity, updated_task.severity),
                ('assigned_to', old.assigned_to, updated_task.assigned_to),
                ('task_type', old.task_type, updated_task.task_type),
                ('due_date', old.due_date, updated_task.due_date),
                ('title', old.title, updated_task.title),
            ]
            for field, old_val, new_val in track_fields:
                record_history(updated_task, request.user, field, old_val, new_val)

            messages.success(request, f'Task {task.ticket_number} updated successfully!')
            return redirect('tasks:detail', pk=pk)
    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/task_edit.html', {
        'form': form,
        'task': task,
        'title': f'Edit {task.ticket_number}',
    })


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, is_active=True)
    if not task.can_edit(request.user):
        messages.error(request, 'Permission denied.')
        return redirect('tasks:detail', pk=pk)

    if request.method == 'POST':
        task.is_active = False
        task.save()
        messages.success(request, f'Task {task.ticket_number} deleted.')
        return redirect('tasks:list')

    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
def my_tasks(request):
    tasks = Task.objects.select_related(
        'task_type', 'priority', 'severity', 'state', 'owner', 'assigned_to'
    ).filter(
        is_active=True
    ).filter(
        Q(owner=request.user) | Q(assigned_to=request.user)
    )

    assigned_tasks = tasks.filter(assigned_to=request.user)
    owned_tasks = tasks.filter(owner=request.user)

    return render(request, 'tasks/my_tasks.html', {
        'assigned_tasks': assigned_tasks,
        'owned_tasks': owned_tasks,
        'total': tasks.count(),
    })


# ─── Task Report ───────────────────────────────────────────────────────────────

@login_required
def task_report(request):
    role = get_user_role(request.user)
    if role not in ('admin', 'supervisor'):
        messages.error(request, 'Access denied. Admin or Supervisor only.')
        return redirect('tasks:list')

    tasks = Task.objects.select_related(
        'task_type', 'priority', 'severity', 'state', 'owner', 'assigned_to'
    ).filter(is_active=True)

    filter_form = TaskFilterForm(request.GET or None)
    tasks = apply_task_filters(tasks, filter_form)

    today = date.today()
    month_start = today.replace(day=1)

    # Aggregate stats
    total = tasks.count()
    open_tasks = tasks.filter(state__is_closed=False).count()
    closed_tasks = tasks.filter(state__is_closed=True).count()
    today_tasks = tasks.filter(created_at__date=today).count()
    overdue_tasks = tasks.filter(
        due_date__lt=today, state__is_closed=False
    ).count()
    this_month = tasks.filter(created_at__date__gte=month_start).count()

    # By state
    by_state = (
        TaskState.objects.filter(is_active=True)
        .annotate(task_count=Count('tasks', filter=Q(tasks__is_active=True)))
        .order_by('order')
    )

    # By priority
    by_priority = (
        Priority.objects.filter(is_active=True)
        .annotate(task_count=Count('tasks', filter=Q(tasks__is_active=True)))
        .order_by('level')
    )

    # By type
    by_type = (
        TaskType.objects.filter(is_active=True)
        .annotate(task_count=Count('tasks', filter=Q(tasks__is_active=True)))
        .order_by('name')
    )

    # Tasks per employee (assigned_to)
    by_employee = (
        User.objects.filter(
            assigned_tasks__is_active=True
        ).annotate(
            task_count=Count('assigned_tasks', filter=Q(assigned_tasks__is_active=True)),
            open_count=Count(
                'assigned_tasks',
                filter=Q(assigned_tasks__is_active=True, assigned_tasks__state__is_closed=False)
            ),
        ).filter(task_count__gt=0).order_by('-task_count')
    )

    # Sub-tables
    pending_tasks = tasks.filter(state__is_closed=False).order_by('-created_at')[:20]
    completed_tasks = tasks.filter(state__is_closed=True).order_by('-updated_at')[:20]

    return render(request, 'tasks/task_report.html', {
        'tasks': tasks.order_by('-created_at')[:50],
        'filter_form': filter_form,
        'total': total,
        'open_tasks': open_tasks,
        'closed_tasks': closed_tasks,
        'today_tasks': today_tasks,
        'overdue_tasks': overdue_tasks,
        'this_month': this_month,
        'by_state': by_state,
        'by_priority': by_priority,
        'by_type': by_type,
        'by_employee': by_employee,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
        'role': role,
        'today': today,
    })


# ─── Admin Config Views ────────────────────────────────────────────────────────

def admin_or_supervisor_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if get_user_role(request.user) not in ('admin', 'supervisor') and not request.user.is_superuser:
            messages.error(request, 'Admin access required.')
            return redirect('tasks:list')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@admin_or_supervisor_required
def task_config(request):
    """Overview page for task configuration."""
    return render(request, 'tasks/task_config.html', {
        'task_types': TaskType.objects.all(),
        'priorities': Priority.objects.all(),
        'severities': Severity.objects.all(),
        'states': TaskState.objects.all(),
    })


def _generic_config_view(request, ModelClass, FormClass, redirect_name, item_name):
    """Reusable config CRUD handler."""
    pk = request.GET.get('edit') or request.POST.get('edit_pk')
    delete_pk = request.GET.get('delete')

    if delete_pk:
        obj = get_object_or_404(ModelClass, pk=delete_pk)
        obj_name = obj.name
        obj.delete()
        messages.success(request, f'{item_name} "{obj_name}" deleted.')
        return redirect(redirect_name)

    instance = get_object_or_404(ModelClass, pk=pk) if pk else None
    form = FormClass(request.POST or None, instance=instance)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'{item_name} saved successfully!')
        return redirect(redirect_name)

    return render(request, 'tasks/task_config_form.html', {
        'form': form,
        'instance': instance,
        'item_name': item_name,
        'redirect_name': redirect_name,
        'items': ModelClass.objects.all(),
    })


@login_required
@admin_or_supervisor_required
def config_task_types(request):
    return _generic_config_view(request, TaskType, TaskTypeForm, 'tasks:config_types', 'Task Type')


@login_required
@admin_or_supervisor_required
def config_priorities(request):
    return _generic_config_view(request, Priority, PriorityForm, 'tasks:config_priorities', 'Priority')


@login_required
@admin_or_supervisor_required
def config_severities(request):
    return _generic_config_view(request, Severity, SeverityForm, 'tasks:config_severities', 'Severity')


@login_required
@admin_or_supervisor_required
def config_states(request):
    return _generic_config_view(request, TaskState, TaskStateForm, 'tasks:config_states', 'Task State')
