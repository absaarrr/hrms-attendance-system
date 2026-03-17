from django import template
from datetime import date

register = template.Library()

@register.filter
def split(value, arg):
    return value.split(arg)

@register.filter
def get_role(user):
    try:
        return user.profile.role
    except Exception:
        return 'admin' if user.is_superuser else 'employee'

@register.simple_tag
def attendance_color(status):
    colors = {
        'present': 'success',
        'approved': 'success',
        'absent': 'danger',
        'leave': 'warning',
        'pending': 'info',
        'rejected': 'secondary',
        'half_day': 'warning',
    }
    return colors.get(status, 'secondary')

@register.filter(name='can_edit')
def can_edit_task(task, user):
    """Usage: {% if task|can_edit:request.user %}"""
    return task.can_edit(user)

@register.simple_tag
def today_date():
    """Returns today's date formatted for URL use: YYYY-MM-DD"""
    return date.today().strftime('%Y-%m-%d')


@register.filter(name='getattr_filter')
def getattr_filter(obj, attr):
    """Usage: {{ form|getattr_filter:'field_name' }} — returns form[attr]"""
    try:
        return obj[attr]
    except (KeyError, TypeError):
        import builtins
        return builtins.getattr(obj, attr, '')


@register.simple_tag(takes_context=True)
def unread_notif_count(context):
    """Returns unread notification count for the current user."""
    try:
        user = context['request'].user
        if user.is_authenticated:
            from apps.notifications.models import Notification
            return Notification.objects.filter(user=user, is_read=False).count()
    except Exception:
        pass
    return 0
