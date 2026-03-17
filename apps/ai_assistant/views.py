import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User

from .models import ChatSession, ChatMessage, AIReport
from .services import process_message, get_or_create_session


def _get_role(user):
    if user.is_superuser:
        return 'admin'
    try:
        return user.profile.role
    except Exception:
        return 'employee'


@login_required
def chat_view(request):
    session_id = request.GET.get('session') or request.session.get('ai_session_id')
    session = get_or_create_session(request.user, session_id)
    request.session['ai_session_id'] = session.pk

    sessions = ChatSession.objects.filter(user=request.user).order_by('-updated_at')[:20]
    messages = session.messages.all()
    reports = AIReport.objects.filter(generated_by=request.user).order_by('-created_at')[:5]

    return render(request, 'ai_assistant/chat.html', {
        'session': session,
        'sessions': sessions,
        'messages': messages,
        'reports': reports,
        'role': _get_role(request.user),
        'has_llm': _has_llm_configured(),
    })


@login_required
@require_POST
def send_message(request):
    """AJAX endpoint to process a chat message."""
    try:
        body = json.loads(request.body)
        user_message = body.get('message', '').strip()
        session_id = body.get('session_id')
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'success': False, 'message': 'Invalid request.'}, status=400)

    if not user_message:
        return JsonResponse({'success': False, 'message': 'Empty message.'}, status=400)

    if len(user_message) > 1000:
        return JsonResponse({'success': False, 'message': 'Message too long (max 1000 chars).'}, status=400)

    session = get_or_create_session(request.user, session_id)
    request.session['ai_session_id'] = session.pk

    result = process_message(user_message, session, request.user)

    return JsonResponse({
        'success': result.get('success', True),
        'message': result.get('message', ''),
        'intent': result.get('intent', ''),
        'data': result.get('data', {}),
        'form_type': result.get('form_type', ''),   # 'create_task' | 'create_employee' | ''
        'follow_up': result.get('follow_up', False),
        'session_id': session.pk,
    })


@login_required
def get_form_options(request):
    """Return live DB options for task/employee creation forms."""
    form_type = request.GET.get('type', 'task')
    data = {}

    if form_type == 'task':
        try:
            from apps.tasks.models import TaskType, Priority, Severity, TaskState
            data['task_types'] = list(TaskType.objects.filter(is_active=True).values('id', 'name'))
            data['priorities'] = list(Priority.objects.filter(is_active=True).order_by('level').values('id', 'name', 'level'))
            data['severities'] = list(Severity.objects.filter(is_active=True).values('id', 'name'))
            data['states'] = list(TaskState.objects.filter(is_active=True, is_closed=False).order_by('order').values('id', 'name'))
        except Exception as e:
            data['error'] = str(e)

    elif form_type == 'employee':
        from apps.employees.models import Department
        data['departments'] = list(Department.objects.values('id', 'name').order_by('name'))

    # Always include assignable users
    users = User.objects.filter(is_active=True).select_related()
    data['users'] = [
        {'id': u.id, 'name': u.get_full_name() or u.username, 'username': u.username}
        for u in users
    ]

    return JsonResponse(data)


@login_required
@require_POST
def submit_form(request):
    """
    Direct form submission endpoint — bypasses LLM entirely.
    Handles create_task and create_employee from the chat form cards.
    """
    try:
        body = json.loads(request.body)
        form_type = body.get('form_type')
        session_id = body.get('session_id')
        form_data = body.get('data', {})
    except Exception:
        return JsonResponse({'success': False, 'message': 'Invalid request.'}, status=400)

    session = get_or_create_session(request.user, session_id)

    # Save user's "submitted form" message
    field_summary = ', '.join(f"{k}: {v}" for k, v in form_data.items() if v)
    ChatMessage.objects.create(
        session=session, role='user',
        content=f"[Form submitted: {form_type}] {field_summary}"
    )

    if form_type == 'create_task':
        result = _submit_create_task(form_data, request.user)
    elif form_type == 'create_employee':
        result = _submit_create_employee(form_data, request.user)
    else:
        result = {'success': False, 'message': f'Unknown form type: {form_type}'}

    # Save assistant response
    ChatMessage.objects.create(
        session=session, role='assistant',
        content=result['message'],
        intent=form_type,
    )

    return JsonResponse({
        'success': result['success'],
        'message': result['message'],
        'data': result.get('data', {}),
        'session_id': session.pk,
    })


def _submit_create_task(data: dict, user) -> dict:
    from apps.tasks.models import Task, TaskType, Priority, Severity, TaskState
    from apps.ai_audit.utils import log_ai_action

    title = data.get('title', '').strip()
    if not title:
        return {'success': False, 'message': '❌ Task title is required.'}

    # Resolve FK fields by ID
    def _get(Model, pk):
        try:
            return Model.objects.get(pk=pk) if pk else None
        except Exception:
            return None

    task_type  = _get(TaskType, data.get('task_type'))
    priority   = _get(Priority, data.get('priority'))
    severity   = _get(Severity, data.get('severity'))
    state      = _get(TaskState, data.get('state'))
    assigned   = _get(User, data.get('assigned_to'))

    # Fall back to first available if not provided
    if not state:
        state = TaskState.objects.filter(is_active=True, is_closed=False).order_by('order').first()
    if not priority:
        priority = Priority.objects.filter(is_active=True).order_by('level').first()
    if not task_type:
        task_type = TaskType.objects.filter(is_active=True).first()
    if not severity:
        severity = Severity.objects.filter(is_active=True).first()

    due_date = data.get('due_date') or None

    task = Task.objects.create(
        title=title,
        description=data.get('description', ''),
        task_type=task_type,
        priority=priority,
        severity=severity,
        state=state,
        owner=user,
        assigned_to=assigned,
        due_date=due_date,
    )

    log_ai_action(
        action_type='create', model_name='Task', object_id=task.pk,
        new_state={'title': task.title, 'assigned_to': str(assigned), 'priority': str(priority), 'state': str(state)},
        user=user, object_repr=str(task),
    )

    assignee_msg = f"assigned to **{assigned.get_full_name() or assigned.username}**" if assigned else "unassigned"
    msg = (
        f"✅ Task created successfully!\n"
        f"• Ticket: `{task.ticket_number}`\n"
        f"• Title: **{title}**\n"
        f"• Type: {task_type} | Priority: {priority} | Severity: {severity}\n"
        f"• State: {state} | {assignee_msg}\n"
        f"• Due: {due_date or 'Not set'}"
    )
    return {'success': True, 'message': msg, 'data': {'task_id': task.pk, 'ticket_number': task.ticket_number}}


def _submit_create_employee(data: dict, user) -> dict:
    from apps.employees.models import Employee, Department
    from apps.ai_audit.utils import log_ai_action

    first = data.get('first_name', '').strip().title()
    last  = data.get('last_name', '').strip().title()
    dept_id = data.get('department')

    if not first or not last:
        return {'success': False, 'message': '❌ First and last name are required.'}

    dept = None
    if dept_id:
        try:
            dept = Department.objects.get(pk=dept_id)
        except Exception:
            pass

    last_emp = Employee.objects.order_by('-id').first()
    emp_id = f"EMP{((last_emp.id + 1) if last_emp else 1):04d}"

    base_email = f"{first.lower()}.{last.lower()}@company.com"
    email = base_email
    counter = 1
    while Employee.objects.filter(employee_email=email).exists():
        email = f"{first.lower()}.{last.lower()}{counter}@company.com"
        counter += 1

    emp = Employee.objects.create(
        employee_id=emp_id,
        first_name=first, last_name=last,
        employee_email=email,
        department=dept,
        date_of_joining=data.get('date_of_joining') or None,
        role=data.get('role', ''),
        phone=data.get('phone', ''),
    )

    log_ai_action(
        action_type='create', model_name='Employee', object_id=emp.pk,
        new_state={'first_name': first, 'last_name': last, 'department': str(dept)},
        user=user, object_repr=str(emp),
    )

    msg = (
        f"✅ Employee **{first} {last}** created!\n"
        f"• ID: `{emp_id}`\n"
        f"• Department: {dept or 'Not set'}\n"
        f"• Email: {email}\n"
        f"_Edit full profile from the Employees section._"
    )
    return {'success': True, 'message': msg, 'data': {'employee_id': emp.pk}}


@login_required
def new_session(request):
    session = ChatSession.objects.create(user=request.user)
    request.session['ai_session_id'] = session.pk
    return redirect(f'/ai-assistant/?session={session.pk}')


@login_required
def session_history(request, session_id):
    session = get_object_or_404(ChatSession, pk=session_id, user=request.user)
    request.session['ai_session_id'] = session.pk
    return redirect(f'/ai-assistant/?session={session.pk}')


@login_required
def reports_list(request):
    role = _get_role(request.user)
    if role in ('admin', 'supervisor'):
        reports = AIReport.objects.select_related('generated_by').all()
    else:
        reports = AIReport.objects.filter(generated_by=request.user)
    return render(request, 'ai_assistant/reports.html', {'reports': reports, 'role': role})


def _has_llm_configured():
    from django.conf import settings
    key = getattr(settings, 'OPENAI_API_KEY', '')
    ollama = getattr(settings, 'OLLAMA_BASE_URL', '')
    return bool((key and key != 'your-openai-key-here') or ollama)