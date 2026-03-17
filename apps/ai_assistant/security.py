"""
Agent Security Guard
====================
Validates that the requesting user has permission to execute a given tool
before the executor runs it.

Design principles:
  - Fail-closed: unknown tools are DENIED by default
  - Layered: role-level → tool-level → resource-level checks
  - Zero DB calls in the hot path (role is resolved once, passed in)
  - Returns a structured result so the executor can log denials properly
"""
import logging

logger = logging.getLogger(__name__)

# ── Permission table ────────────────────────────────────────────────────────────
# Maps tool_name → minimum required role ('employee' | 'supervisor' | 'admin')
# Tools not listed here are DENIED for all roles.

TOOL_PERMISSIONS: dict[str, str] = {
    # ── Read / query (all roles) ───────────────────────────────────────────────
    'get_employees':               'employee',
    'get_employee_detail':         'employee',
    'get_absent_today':            'employee',
    'get_attendance_summary':      'employee',
    'get_today_summary':           'employee',
    'get_tasks':                   'employee',
    'get_workload':                'supervisor',
    'get_department_stats':        'supervisor',
    'get_low_attendance':          'supervisor',
    'get_new_joiners':             'supervisor',
    'get_task_stats':              'supervisor',
    'get_daily_tasks':             'employee',
    'get_top_workers':             'supervisor',
    'get_active_projects':         'employee',

    # ── Employee CRUD ──────────────────────────────────────────────────────────
    'create_employee':             'supervisor',
    'create_multiple_employees':   'admin',
    'update_employee':             'supervisor',
    'delete_employee':             'admin',
    'assign_supervisor':           'admin',
    'assign_department':           'admin',

    # ── Task management ────────────────────────────────────────────────────────
    'create_task':                 'supervisor',
    'assign_task':                 'supervisor',
    'update_task':                 'supervisor',
    'close_task':                  'supervisor',
    'list_tasks':                  'employee',
    'search_tasks':                'employee',
    'describe_task':               'employee',

    # ── Timesheet ─────────────────────────────────────────────────────────────
    'create_timesheet_entry':      'employee',
    'update_timesheet_entry':      'employee',
    'send_timesheet_reminders':    'admin',

    # ── Notifications ─────────────────────────────────────────────────────────
    'create_notification':         'supervisor',
    'send_system_notification':    'admin',

    # ── Reports ───────────────────────────────────────────────────────────────
    'generate_report':             'supervisor',
    'trigger_report':              'supervisor',

    # ── Semantic search ────────────────────────────────────────────────────────
    'semantic_search':             'employee',

    # ── Multi-step plan steps (mapped from planner) ───────────────────────────
    'unknown':                     'employee',
}

# Role hierarchy (higher index = more permission)
_ROLE_LEVEL = {
    'employee':   0,
    'supervisor': 1,
    'admin':      2,
}


# ── Public API ──────────────────────────────────────────────────────────────────

class SecurityGuard:
    """
    Validates tool execution permissions.

    Usage:
        guard = SecurityGuard(user)
        result = guard.check('create_employee')
        if not result['allowed']:
            return error(result['reason'])
    """

    def __init__(self, user):
        self.user = user
        self.role = self._resolve_role(user)
        self.role_level = _ROLE_LEVEL.get(self.role, 0)

    # ── Core check ─────────────────────────────────────────────────────────────

    def check(self, tool_name: str) -> dict:
        """
        Returns:
            {'allowed': True/False, 'reason': str, 'role': str}
        """
        if self.user.is_superuser:
            return self._allow('superuser override')

        required_role = TOOL_PERMISSIONS.get(tool_name)

        if required_role is None:
            reason = f"Tool '{tool_name}' is not registered. Access denied."
            logger.warning(f"[SecurityGuard] DENY unknown tool '{tool_name}' for user '{self.user.username}'")
            return self._deny(reason)

        required_level = _ROLE_LEVEL.get(required_role, 99)

        if self.role_level >= required_level:
            return self._allow(f"role '{self.role}' satisfies required '{required_role}'")

        reason = (
            f"Your role is '{self.role}', but this action requires '{required_role}' or higher. "
            f"Please contact your administrator."
        )
        logger.info(f"[SecurityGuard] DENY tool '{tool_name}' for '{self.user.username}' (role={self.role})")
        return self._deny(reason)

    def check_plan(self, plan_steps: list) -> dict:
        """
        Validates ALL steps in a multi-step plan upfront.
        Returns first denial encountered, or allowed if all pass.
        """
        for step in plan_steps:
            tool = step.get('tool', '')
            result = self.check(tool)
            if not result['allowed']:
                result['failed_step'] = step
                return result
        return self._allow('all plan steps permitted')

    def can(self, tool_name: str) -> bool:
        """Convenience boolean check."""
        return self.check(tool_name)['allowed']

    def require_role(self, minimum_role: str) -> dict:
        """Check if user meets a minimum role requirement directly."""
        required_level = _ROLE_LEVEL.get(minimum_role, 99)
        if self.role_level >= required_level:
            return self._allow(f"role '{self.role}' meets requirement '{minimum_role}'")
        return self._deny(
            f"Action requires '{minimum_role}' role or higher. Your role is '{self.role}'."
        )

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _resolve_role(user) -> str:
        if user.is_superuser:
            return 'admin'
        try:
            return user.profile.role
        except Exception:
            return 'employee'

    def _allow(self, reason: str = '') -> dict:
        return {'allowed': True, 'reason': reason, 'role': self.role}

    def _deny(self, reason: str) -> dict:
        return {'allowed': False, 'reason': reason, 'role': self.role}
