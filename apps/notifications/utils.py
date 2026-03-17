"""
Central notification helper.
Usage:
    from apps.notifications.utils import create_notification
    create_notification(user=user, title='...', message='...', notif_type='leave_request')
"""
from django.contrib.auth.models import User


def create_notification(user, title, message, notif_type='general',
                         related_id=None, action_url='', action_label='View'):
    """Create a single notification for one user. Safe to call from anywhere."""
    try:
        from .models import Notification
        Notification.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=notif_type,
            related_id=related_id,
            action_url=action_url,
            action_label=action_label,
        )
    except Exception:
        pass  # Never let notification errors break the main flow


def notify_admins(title, message, notif_type='general', related_id=None, action_url=''):
    """Broadcast a notification to all admin users."""
    admins = User.objects.filter(profile__role='admin')
    for u in admins:
        create_notification(u, title, message, notif_type, related_id, action_url)


def notify_supervisors(title, message, notif_type='general', related_id=None, action_url=''):
    """Broadcast to all supervisors."""
    supervisors = User.objects.filter(profile__role='supervisor')
    for u in supervisors:
        create_notification(u, title, message, notif_type, related_id, action_url)


def notify_admins_and_supervisors(title, message, notif_type='general', related_id=None, action_url=''):
    users = User.objects.filter(profile__role__in=['admin', 'supervisor'])
    for u in users:
        create_notification(u, title, message, notif_type, related_id, action_url)


def unread_count(user):
    """Return unread notification count for a user (used in navbar badge)."""
    try:
        from .models import Notification
        return Notification.objects.filter(user=user, is_read=False).count()
    except Exception:
        return 0
