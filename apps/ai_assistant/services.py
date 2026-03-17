"""
Conversation orchestrator — ties together LLM, tools, and session management.

v2: Routes through the new HRMSAgent (agent.py) which adds:
  - Multi-step planning (planner.py)
  - Role-based security guard (security.py)
  - Session memory (memory.py)
  - Step executor with retry (executor.py)

All existing single-step behaviour, form cards, and follow-up flows
are preserved exactly — agent.py handles those paths identically.
"""
import logging
from .models import ChatSession, ChatMessage
from .llm import parse_intent
from .tools import route_intent

logger = logging.getLogger(__name__)

FORM_INTENTS = {
    'create_task':     'create_task',
    'create_employee': 'create_employee',
}


def process_message(user_message: str, session: ChatSession, user) -> dict:
    """
    Main entry point called by views.py.
    Delegates to HRMSAgent which handles both single-step and multi-step execution.
    All existing behaviour (form cards, follow-ups, single-step tools) is preserved.
    """
    try:
        from .agent import agent_process_message
        return agent_process_message(user_message, session, user)
    except Exception as e:
        logger.error(f"Agent pipeline failed, falling back to legacy: {e}")
        return _legacy_process_message(user_message, session, user)


def _legacy_process_message(user_message: str, session: ChatSession, user) -> dict:
    """
    Original single-step pipeline — used as fallback if agent fails.
    Kept 100% intact to ensure zero downtime on any agent-level exception.
    """
    ChatMessage.objects.create(session=session, role='user', content=user_message)

    recent = list(session.messages.order_by('-created_at')[:8])[::-1]
    history = [{'role': m.role, 'content': m.content} for m in recent]

    pending = _get_pending_context(session)
    if pending:
        _clear_pending(session)
        user_message = _merge_followup(pending, user_message)

    try:
        intent_data = parse_intent(user_message, history)
    except Exception as e:
        logger.error(f"Intent parsing failed: {e}")
        intent_data = {
            'intent': 'unknown', 'data': {}, 'missing': [],
            'follow_up': '', 'natural_response': '',
        }

    intent = intent_data.get('intent', 'unknown')
    prefilled = intent_data.get('data', {})

    if intent in FORM_INTENTS:
        form_type = FORM_INTENTS[intent]
        msg = _form_intro(form_type, prefilled)
        _save_assistant(session, msg, intent=intent, meta={'form_type': form_type, 'prefilled': prefilled})
        if session.title == 'New Chat' and len(user_message) > 5:
            session.title = user_message[:50]
            session.save(update_fields=['title'])
        return {'success': True, 'message': msg, 'intent': intent,
                'data': {'prefilled': prefilled}, 'form_type': form_type, 'follow_up': False}

    if intent_data.get('follow_up') and intent_data.get('missing'):
        follow_up_msg = intent_data['follow_up']
        _save_assistant(session, follow_up_msg, intent=intent, meta={
            'pending_intent': intent, 'pending_data': prefilled,
            'missing': intent_data.get('missing', []), 'awaiting_followup': True,
        })
        return {'success': True, 'message': follow_up_msg, 'intent': intent,
                'data': {}, 'form_type': '', 'follow_up': True}

    result = route_intent(intent_data, user)
    _save_assistant(session, result['message'], intent=intent, meta={
        'intent_data': intent_data, 'tool_result': result.get('data', {}),
    })

    if session.title == 'New Chat' and len(user_message) > 5:
        session.title = user_message[:50]
        session.save(update_fields=['title'])

    return {'success': result.get('success', True), 'message': result['message'],
            'intent': intent, 'data': result.get('data', {}), 'form_type': '', 'follow_up': False}


# ── Shared helpers (used by both legacy path and agent.py) ──────────────────────

def get_or_create_session(user, session_id=None):
    if session_id:
        try:
            return ChatSession.objects.get(pk=session_id, user=user)
        except ChatSession.DoesNotExist:
            pass
    return ChatSession.objects.create(user=user)


def _save_assistant(session, content, intent=None, meta=None):
    ChatMessage.objects.create(
        session=session, role='assistant',
        content=content, intent=intent or '', meta=meta or {},
    )


def _get_pending_context(session):
    last = session.messages.filter(role='assistant').order_by('-created_at').first()
    if last and last.meta.get('awaiting_followup'):
        return last.meta
    return None


def _clear_pending(session):
    last = session.messages.filter(role='assistant').order_by('-created_at').first()
    if last and last.meta.get('awaiting_followup'):
        last.meta['awaiting_followup'] = False
        last.save(update_fields=['meta'])


def _merge_followup(pending, new_message):
    pending_data = pending.get('pending_data', {})
    intent = pending.get('pending_intent', '')
    parts = [f"{k}: {v}" for k, v in pending_data.items() if v]
    combined = f"[Continue intent: {intent}] "
    if parts:
        combined += f"Previous data: {', '.join(parts)}. "
    combined += f"User reply: {new_message}"
    return combined


def _form_intro(form_type, prefilled):
    if form_type == 'create_task':
        title_hint = f' (pre-filled: **{prefilled["title"]}**)' if prefilled.get('title') else ''
        assignee_hint = f', assignee: **{prefilled["assigned_to"]}**' if prefilled.get('assigned_to') else ''
        return f"📋 Please fill in the task details{title_hint}{assignee_hint}:"
    elif form_type == 'create_employee':
        name = f"{prefilled.get('first_name', '')} {prefilled.get('last_name', '')}".strip()
        hint = f' (pre-filled: **{name}**)' if name else ''
        return f"👤 Please fill in the employee details{hint}:"
    return "Please fill in the required details:"
