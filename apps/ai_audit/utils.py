"""
Utility functions for logging AI actions.
Usage:
    from apps.ai_audit.utils import log_ai_action
    log_ai_action(
        action_type='update',
        model_name='Employee',
        object_id=emp.pk,
        previous_state={'department': 'HR'},
        new_state={'department': 'IT'},
        user=request.user,
        object_repr=str(emp),
    )
"""
from .models import AIActionLog


def log_ai_action(
    action_type: str,
    model_name: str,
    object_id=None,
    previous_state: dict = None,
    new_state: dict = None,
    user=None,
    object_repr: str = '',
    executed_by: str = 'AI',
) -> AIActionLog:
    """Create and return an AIActionLog entry."""
    return AIActionLog.objects.create(
        action_type=action_type,
        model_name=model_name,
        object_id=str(object_id) if object_id is not None else '',
        previous_state=previous_state or {},
        new_state=new_state or {},
        user=user,
        object_repr=object_repr,
        executed_by=executed_by,
    )
