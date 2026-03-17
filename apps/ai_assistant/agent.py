"""
Agent Orchestrator
==================
The main controller for the upgraded HRMS AI Agent.

Pipeline:
    User Prompt
        ↓
    Intent Understanding (llm.py — preserved exactly)
        ↓
    Form intents → return form card immediately (existing behaviour)
        ↓
    Agent Planner (planner.py) → builds step plan
        ↓
    Security Guard (security.py) → validate all steps upfront
        ↓
    Agent Executor (executor.py) → run steps with memory
        ↓
    AI Audit Logging (ai_audit)
        ↓
    Final Response

This module is a REPLACEMENT for services.py's process_message() — but
services.py still exists for backward compatibility (views.py imports it).
The agent.py is called by a new upgraded process_message() in services.py.

Design principles:
  - All existing single-step functionality works identically
  - Multi-step is transparently activated only for compound commands
  - Zero breaking changes to views.py, urls.py, or templates
"""
import logging
from .models import ChatSession, ChatMessage
from .llm import parse_intent
from .planner import create_plan
from .executor import AgentExecutor
from .memory import AgentMemory
from .security import SecurityGuard

logger = logging.getLogger(__name__)

# Intents that return an interactive form card (unchanged behaviour)
FORM_INTENTS = {
    'create_task':     'create_task',
    'create_employee': 'create_employee',
}


class HRMSAgent:
    """
    Main agent controller.

    Usage:
        agent = HRMSAgent(user, session)
        result = agent.process("Add 3 interns in Engineering and assign onboarding tasks")
    """

    def __init__(self, user, session: ChatSession):
        self.user = user
        self.session = session
        self.guard = SecurityGuard(user)
        # Use Django session pk as memory namespace
        self.memory = AgentMemory(f"session_{session.pk}")

    def process(self, user_message: str) -> dict:
        """
        Full agent pipeline. Returns a result dict compatible with
        the existing views.py JsonResponse format.
        """
        # 1. Save user message
        ChatMessage.objects.create(
            session=self.session, role='user', content=user_message
        )

        # 2. Build conversation history for LLM context
        recent = list(self.session.messages.order_by('-created_at')[:8])[::-1]
        history = [{'role': m.role, 'content': m.content} for m in recent]

        # 3. Check for pending follow-up context (existing behaviour)
        pending = self._get_pending_context()
        if pending:
            self._clear_pending()
            user_message = self._merge_followup(pending, user_message)

        # 4. Parse intent (uses existing llm.py — no changes there)
        try:
            intent_data = parse_intent(user_message, history)
        except Exception as e:
            logger.error(f"[Agent] Intent parsing failed: {e}")
            intent_data = {
                'intent': 'unknown', 'data': {}, 'missing': [],
                'follow_up': '', 'natural_response': '',
            }

        intent = intent_data.get('intent', 'unknown')
        prefilled = intent_data.get('data', {})

        # 5. Form intents → return interactive form card (UNCHANGED behaviour)
        if intent in FORM_INTENTS:
            form_type = FORM_INTENTS[intent]
            msg = self._form_intro(form_type, prefilled)
            self._save_assistant(msg, intent=intent, meta={
                'form_type': form_type, 'prefilled': prefilled
            })
            self._maybe_update_session_title(user_message)
            return {
                'success': True, 'message': msg, 'intent': intent,
                'data': {'prefilled': prefilled},
                'form_type': form_type, 'follow_up': False,
                'is_multi_step': False,
            }

        # 6. Follow-up for non-form intents (UNCHANGED behaviour)
        if intent_data.get('follow_up') and intent_data.get('missing'):
            follow_up_msg = intent_data['follow_up']
            self._save_assistant(follow_up_msg, intent=intent, meta={
                'pending_intent': intent, 'pending_data': prefilled,
                'missing': intent_data.get('missing', []),
                'awaiting_followup': True,
            })
            return {
                'success': True, 'message': follow_up_msg, 'intent': intent,
                'data': {}, 'form_type': '', 'follow_up': True,
                'is_multi_step': False,
            }

        # 7. Build execution plan
        plan = create_plan(user_message, intent_data, history)
        is_multi = plan.get('is_multi_step', False)

        # 8. Security check — validate all steps upfront
        security_result = self.guard.check_plan(plan.get('steps', []))
        if not security_result['allowed']:
            error_msg = f"🔒 **Permission Denied**\n{security_result['reason']}"
            self._save_assistant(error_msg, intent=intent)
            return {
                'success': False, 'message': error_msg, 'intent': intent,
                'data': {}, 'form_type': '', 'follow_up': False,
                'is_multi_step': False,
            }

        # 9. Execute the plan
        executor = AgentExecutor(self.user, self.memory)
        execution = executor.run(plan)

        final_message = execution['final_message']

        # 10. Save agent response
        self._save_assistant(final_message, intent=intent, meta={
            'plan': plan,
            'execution_summary': {
                'steps_run': execution['steps_run'],
                'steps_ok': execution['steps_ok'],
                'steps_failed': execution['steps_failed'],
            },
        })

        self._maybe_update_session_title(user_message)

        return {
            'success': execution['success'],
            'message': final_message,
            'intent': intent,
            'data': execution.get('results', [{}])[-1].get('data', {}),
            'form_type': '',
            'follow_up': False,
            'is_multi_step': is_multi,
            'steps_run': execution['steps_run'],
            'steps_ok': execution['steps_ok'],
        }

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _save_assistant(self, content: str, intent: str = '', meta: dict = None):
        ChatMessage.objects.create(
            session=self.session, role='assistant',
            content=content, intent=intent or '',
            meta=meta or {},
        )

    def _maybe_update_session_title(self, message: str):
        if self.session.title == 'New Chat' and len(message) > 5:
            self.session.title = message[:50]
            self.session.save(update_fields=['title'])

    def _get_pending_context(self):
        last = self.session.messages.filter(
            role='assistant'
        ).order_by('-created_at').first()
        if last and last.meta.get('awaiting_followup'):
            return last.meta
        return None

    def _clear_pending(self):
        last = self.session.messages.filter(
            role='assistant'
        ).order_by('-created_at').first()
        if last and last.meta.get('awaiting_followup'):
            last.meta['awaiting_followup'] = False
            last.save(update_fields=['meta'])

    @staticmethod
    def _merge_followup(pending: dict, new_message: str) -> str:
        pending_data = pending.get('pending_data', {})
        intent = pending.get('pending_intent', '')
        parts = [f"{k}: {v}" for k, v in pending_data.items() if v]
        combined = f"[Continue intent: {intent}] "
        if parts:
            combined += f"Previous data: {', '.join(parts)}. "
        combined += f"User reply: {new_message}"
        return combined

    @staticmethod
    def _form_intro(form_type: str, prefilled: dict) -> str:
        if form_type == 'create_task':
            title_hint = f' (pre-filled: **{prefilled["title"]}**)' if prefilled.get('title') else ''
            assignee_hint = f', assignee: **{prefilled["assigned_to"]}**' if prefilled.get('assigned_to') else ''
            return f"📋 Please fill in the task details{title_hint}{assignee_hint}:"
        elif form_type == 'create_employee':
            name = f"{prefilled.get('first_name', '')} {prefilled.get('last_name', '')}".strip()
            hint = f' (pre-filled: **{name}**)' if name else ''
            return f"👤 Please fill in the employee details{hint}:"
        return "Please fill in the required details:"


# ── Standalone process function (called by upgraded services.py) ───────────────

def agent_process_message(user_message: str, session: ChatSession, user) -> dict:
    """
    Drop-in replacement for services.process_message() that routes
    through the full agent pipeline.
    """
    agent = HRMSAgent(user, session)
    return agent.process(user_message)
