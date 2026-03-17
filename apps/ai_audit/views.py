from functools import wraps
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import AIActionLog
from .services import revert_ai_action


def admin_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        is_admin = request.user.is_superuser
        if not is_admin:
            try:
                is_admin = request.user.profile.role == 'admin'
            except Exception:
                pass
        if not is_admin:
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden(
                '<h1>403 Forbidden</h1><p>AI Audit logs are for Admins only.</p>'
            )
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@admin_only
def ai_action_logs_view(request):
    """Admin view: list all AI action logs."""
    logs = AIActionLog.objects.select_related('user').order_by('-timestamp')

    # Filters
    action_filter = request.GET.get('action', '')
    model_filter = request.GET.get('model', '')
    reverted_filter = request.GET.get('reverted', '')

    if action_filter:
        logs = logs.filter(action_type=action_filter)
    if model_filter:
        logs = logs.filter(model_name__icontains=model_filter)
    if reverted_filter == '1':
        logs = logs.filter(reverted=True)
    elif reverted_filter == '0':
        logs = logs.filter(reverted=False)

    logs = logs[:200]

    # Stats
    total = AIActionLog.objects.count()
    reverted_count = AIActionLog.objects.filter(reverted=True).count()
    action_counts = {
        'create': AIActionLog.objects.filter(action_type='create').count(),
        'update': AIActionLog.objects.filter(action_type='update').count(),
        'delete': AIActionLog.objects.filter(action_type='delete').count(),
    }

    return render(request, 'ai_audit/ai_logs.html', {
        'logs': logs,
        'total': total,
        'reverted_count': reverted_count,
        'action_counts': action_counts,
        'action_filter': action_filter,
        'model_filter': model_filter,
        'reverted_filter': reverted_filter,
    })


@login_required
@admin_only
@require_POST
def revert_action(request, log_id):
    """Revert an AI action."""
    success, message = revert_ai_action(log_id, reverted_by=request.user)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': success, 'message': message})
    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)
    return redirect('ai_audit:logs')
