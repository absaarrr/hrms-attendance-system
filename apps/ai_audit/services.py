"""
Revert AI actions by restoring previous model state.
"""
import importlib
from django.apps import apps as django_apps

from .models import AIActionLog


def _get_model(model_name: str):
    """Find a Django model by name across all installed apps."""
    for model in django_apps.get_models():
        if model.__name__ == model_name:
            return model
    return None


def revert_ai_action(log_id: int, reverted_by=None) -> tuple[bool, str]:
    """
    Attempt to revert an AI action.

    Returns (success: bool, message: str)
    """
    try:
        log = AIActionLog.objects.get(pk=log_id)
    except AIActionLog.DoesNotExist:
        return False, f'Log #{log_id} not found.'

    if log.reverted:
        return False, f'Action #{log_id} has already been reverted.'

    if log.action_type == 'query' or log.action_type == 'report':
        return False, 'Query/report actions cannot be reverted.'

    model_class = _get_model(log.model_name)
    if not model_class:
        return False, f'Model "{log.model_name}" not found. Cannot revert.'

    try:
        if log.action_type == 'create':
            # Undo a create → delete the object
            if log.object_id:
                try:
                    obj = model_class.objects.get(pk=log.object_id)
                    obj_repr = str(obj)
                    obj.delete()
                    _mark_reverted(log, f'Deleted {log.model_name} #{log.object_id}')
                    return True, f'✅ Reverted: Deleted {log.model_name} "{obj_repr}".'
                except model_class.DoesNotExist:
                    _mark_reverted(log, 'Object already deleted.')
                    return True, f'Object {log.model_name} #{log.object_id} was already deleted.'

        elif log.action_type == 'update':
            # Undo an update → restore previous_state fields
            if not log.previous_state:
                return False, 'No previous state recorded. Cannot revert update.'
            try:
                obj = model_class.objects.get(pk=log.object_id)
                for field, value in log.previous_state.items():
                    if hasattr(obj, field):
                        setattr(obj, field, value)
                obj.save()
                _mark_reverted(log, f'Restored fields: {list(log.previous_state.keys())}')
                return True, f'✅ Reverted: Restored {log.model_name} #{log.object_id} to previous state.'
            except model_class.DoesNotExist:
                return False, f'{log.model_name} #{log.object_id} no longer exists.'

        elif log.action_type == 'delete':
            # Undo a delete → recreate using previous_state
            if not log.previous_state:
                return False, 'No previous state recorded. Cannot recreate deleted object.'
            try:
                # Remove primary key to let Django assign a new one (or keep original)
                state = dict(log.previous_state)
                # Attempt to restore with original pk
                obj = model_class(**state)
                obj.save()
                _mark_reverted(log, f'Recreated {log.model_name}')
                return True, f'✅ Reverted: Recreated {log.model_name} from saved state.'
            except Exception as e:
                return False, f'Failed to recreate {log.model_name}: {str(e)}'

        else:
            return False, f'Revert not supported for action type "{log.action_type}".'

    except Exception as e:
        return False, f'Revert failed: {str(e)}'


def _mark_reverted(log: AIActionLog, note: str):
    log.reverted = True
    log.revert_note = note
    log.save(update_fields=['reverted', 'revert_note'])
