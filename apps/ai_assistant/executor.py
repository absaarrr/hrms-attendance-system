"""
Agent Executor
==============
Executes a plan produced by planner.py step by step.

Responsibilities:
  - Resolve memory references in step parameters (e.g. IDs from earlier steps)
  - Call the correct tool from tools.py for each step
  - Handle multi-employee loops (create_multiple_employees)
  - Retry each step once on transient failure
  - Aggregate results into a structured ExecutionResult
  - Store outputs in AgentMemory for later steps to reference

ExecutionResult:
{
    'success': bool,
    'steps_run': int,
    'steps_ok': int,
    'steps_failed': int,
    'results': [   # one entry per step
        {
            'step': int,
            'tool': str,
            'success': bool,
            'message': str,
            'data': dict,
        }
    ],
    'final_message': str,   # combined human-readable summary
    'memory_snapshot': dict,
}
"""
import logging
from .memory import AgentMemory
from .tools import route_intent, _extended_router

logger = logging.getLogger(__name__)

MAX_RETRIES = 1  # retry each failed step once


class AgentExecutor:
    """
    Executes a Plan dict produced by planner.py.

    Usage:
        executor = AgentExecutor(user, memory)
        result = executor.run(plan)
    """

    def __init__(self, user, memory: AgentMemory):
        self.user = user
        self.memory = memory

    def run(self, plan: dict) -> dict:
        """Execute all steps in the plan sequentially."""
        steps = plan.get('steps', [])
        results = []
        steps_ok = 0
        steps_failed = 0

        for step_def in steps:
            step_num = step_def.get('step', 0)
            tool_name = step_def.get('tool', '')
            params = dict(step_def.get('parameters', {}))
            description = step_def.get('description', tool_name)

            logger.info(f"[Executor] Step {step_num}: {tool_name} — {description}")

            # Resolve memory references in parameters
            params = self._resolve_memory_refs(params)

            # Build intent_data compatible with existing route_intent()
            intent_data = {
                'intent': tool_name,
                'data': params,
                'missing': [],
                'follow_up': '',
            }

            # Execute with retry
            result = self._execute_with_retry(tool_name, intent_data)

            # Store outputs in memory for dependent steps
            self._store_outputs(tool_name, result, step_num)

            step_result = {
                'step': step_num,
                'tool': tool_name,
                'description': description,
                'success': result.get('success', False),
                'message': result.get('message', ''),
                'data': result.get('data', {}),
            }
            results.append(step_result)

            if result.get('success', False):
                steps_ok += 1
            else:
                steps_failed += 1
                # Stop execution if a critical step fails
                if step_def.get('critical', True) and steps_ok == 0:
                    logger.warning(f"[Executor] Step {step_num} failed critically — stopping plan")
                    break

        final_message = self._build_summary(results, plan.get('goal', ''))

        return {
            'success': steps_failed == 0,
            'steps_run': len(results),
            'steps_ok': steps_ok,
            'steps_failed': steps_failed,
            'results': results,
            'final_message': final_message,
            'memory_snapshot': self.memory.snapshot(),
        }

    # ── Step execution ─────────────────────────────────────────────────────────

    def _execute_with_retry(self, tool_name: str, intent_data: dict) -> dict:
        """Execute a single tool with one retry on failure."""
        # Special handler: create_multiple_employees needs a loop
        if tool_name == 'create_multiple_employees':
            return self._exec_create_multiple(intent_data['data'])

        # Special handler: bulk notification to a list of users
        if tool_name == 'create_notification' and 'users_from_memory' in intent_data['data']:
            return self._exec_bulk_notification(intent_data['data'])

        # Special handler: bulk task assignment to a list of users
        if tool_name == 'assign_task' and 'assigned_to_memory' in intent_data['data']:
            return self._exec_bulk_assign_task(intent_data['data'])

        # Standard single tool execution
        for attempt in range(MAX_RETRIES + 1):
            try:
                result = _extended_router(intent_data, self.user)
                if result.get('success', False) or attempt == MAX_RETRIES:
                    return result
                logger.info(f"[Executor] Retrying tool '{tool_name}' (attempt {attempt + 1})")
            except Exception as e:
                logger.error(f"[Executor] Tool '{tool_name}' raised exception: {e}")
                if attempt == MAX_RETRIES:
                    return {'success': False, 'message': f"Tool error: {str(e)}", 'data': {}}

        return {'success': False, 'message': f"Tool '{tool_name}' failed after retries.", 'data': {}}

    # ── Special execution handlers ─────────────────────────────────────────────

    def _exec_create_multiple(self, params: dict) -> dict:
        """Create N employees in a loop, storing their IDs in memory."""
        from apps.employees.models import Employee, Department
        from apps.ai_audit.utils import log_ai_action

        count = int(params.get('count', 1))
        dept_name = params.get('department', '')
        supervisor_name = params.get('supervisor', '')
        designation = params.get('designation', '')

        # Resolve department
        dept = None
        if dept_name:
            from apps.employees.models import Department
            dept = Department.objects.filter(name__icontains=dept_name).first()
            if not dept:
                dept = Department.objects.create(name=dept_name.title())

        # Resolve supervisor
        supervisor_emp = None
        if supervisor_name:
            supervisor_emp = Employee.objects.filter(
                first_name__icontains=supervisor_name.split()[0]
            ).first()

        created_ids = []
        created_names = []

        for i in range(1, count + 1):
            # Generate employee ID
            last_emp = Employee.objects.order_by('-id').first()
            next_num = (last_emp.id + 1) if last_emp else 1
            emp_id = f"EMP{next_num:04d}"

            # Use generic name placeholder — admin can edit later
            first = f"New{next_num}"
            last = dept_name.replace(' ', '') if dept_name else 'Employee'
            email = f"{first.lower()}.{last.lower()}@company.com"

            counter = 1
            while Employee.objects.filter(employee_email=email).exists():
                email = f"{first.lower()}.{last.lower()}{counter}@company.com"
                counter += 1

            emp = Employee.objects.create(
                employee_id=emp_id,
                first_name=first,
                last_name=last,
                employee_email=email,
                department=dept,
                supervisor=supervisor_emp,
                role=designation or '',
            )

            log_ai_action(
                action_type='create',
                model_name='Employee',
                object_id=emp.pk,
                new_state={'first_name': first, 'department': str(dept), 'supervisor': str(supervisor_emp)},
                user=self.user,
                object_repr=str(emp),
            )

            created_ids.append(emp.pk)
            created_names.append(emp.get_full_name())

        # Store in memory for later steps
        self.memory.set('employee_ids', created_ids)
        self.memory.set('employee_names', created_names)

        msg = (
            f"✅ Created **{count}** employee(s) in **{dept_name or 'Unknown'}** department:\n"
            + "\n".join(f"• {name}" for name in created_names)
            + "\n_Edit names and details from the Employees section._"
        )
        return {'success': True, 'message': msg, 'data': {'employee_ids': created_ids}}

    def _exec_bulk_notification(self, params: dict) -> dict:
        """Send a notification to all employees in memory."""
        try:
            from apps.notifications.utils import create_notification
            from django.contrib.auth.models import User as DjangoUser
            from apps.employees.models import Employee

            mem_key = params.get('users_from_memory', 'employee_ids')
            employee_ids = self.memory.get(mem_key, [])
            message_text = params.get('message', 'You have a new notification from the HRMS system.')
            action_url = params.get('action_url', '/')

            if not employee_ids:
                return {'success': False, 'message': "No employee IDs in memory for bulk notification.", 'data': {}}

            sent = 0
            for emp_id in employee_ids:
                try:
                    emp = Employee.objects.get(pk=emp_id)
                    if emp.user:
                        create_notification(
                            user=emp.user,
                            title='HRMS Notification',
                            message=message_text,
                            notif_type='general',
                            action_url=action_url,
                        )
                        sent += 1
                except Exception as e:
                    logger.warning(f"[Executor] Notification failed for emp_id {emp_id}: {e}")

            return {
                'success': True,
                'message': f"✅ Sent notifications to **{sent}** employee(s).",
                'data': {'notifications_sent': sent},
            }
        except Exception as e:
            return {'success': False, 'message': f"Notification error: {e}", 'data': {}}

    def _exec_bulk_assign_task(self, params: dict) -> dict:
        """Assign a task to all employees stored in memory."""
        try:
            from apps.tasks.models import Task
            from apps.employees.models import Employee
            from apps.ai_audit.utils import log_ai_action

            mem_key = params.get('assigned_to_memory', 'employee_ids')
            employee_ids = self.memory.get(mem_key, [])
            task_title = params.get('title', '')

            if not task_title:
                return {'success': False, 'message': "Task title required for bulk assignment.", 'data': {}}
            if not employee_ids:
                return {'success': False, 'message': "No employee IDs in memory for bulk assignment.", 'data': {}}

            task = Task.objects.filter(title__icontains=task_title).first()
            if not task:
                return {'success': False, 'message': f"Task '{task_title}' not found.", 'data': {}}

            assigned_count = 0
            for emp_id in employee_ids:
                try:
                    emp = Employee.objects.get(pk=emp_id)
                    if emp.user:
                        prev = {'assigned_to': str(task.assigned_to)}
                        task.assigned_to = emp.user
                        task.save(update_fields=['assigned_to'])
                        log_ai_action(
                            action_type='update', model_name='Task',
                            object_id=task.pk,
                            previous_state=prev,
                            new_state={'assigned_to': str(emp.user)},
                            user=self.user, object_repr=str(task),
                        )
                        assigned_count += 1
                except Exception as e:
                    logger.warning(f"[Executor] Task assign failed for emp_id {emp_id}: {e}")

            return {
                'success': True,
                'message': f"✅ Task **{task_title}** assigned to **{assigned_count}** employee(s).",
                'data': {'assigned_count': assigned_count},
            }
        except Exception as e:
            return {'success': False, 'message': f"Bulk assign error: {e}", 'data': {}}

    # ── Memory resolution ──────────────────────────────────────────────────────

    def _resolve_memory_refs(self, params: dict) -> dict:
        """
        Replace memory reference keys with actual values.
        e.g. if params has 'employees_from_memory': 'employee_ids',
        replace it with 'employee_ids': [actual list from memory]
        """
        resolved = {}
        for key, value in params.items():
            if key.endswith('_from_memory') and isinstance(value, str):
                actual_key = key.replace('_from_memory', '')
                mem_value = self.memory.get(value)
                if mem_value is not None:
                    resolved[actual_key] = mem_value
                    resolved[key] = value  # keep original ref too
            else:
                resolved[key] = value
        return resolved

    # ── Output storage ─────────────────────────────────────────────────────────

    def _store_outputs(self, tool_name: str, result: dict, step_num: int) -> None:
        """Store tool outputs in memory for downstream steps."""
        data = result.get('data', {})
        if not data:
            return

        # Employee creation → store IDs
        if tool_name in ('create_employee', 'create_multiple_employees'):
            if 'employee_id' in data:
                self.memory.append('employee_ids', data['employee_id'])
            if 'employee_ids' in data:
                self.memory.extend('employee_ids', data['employee_ids'])

        # Task creation → store task ID
        if tool_name == 'create_task':
            if 'task_id' in data:
                self.memory.set('last_task_id', data['task_id'])
                self.memory.set('last_task_title', data.get('ticket_number', ''))

        # Generic: store step output for reference
        self.memory.set(f'step_{step_num}_result', data)

    # ── Summary builder ────────────────────────────────────────────────────────

    def _build_summary(self, results: list, goal: str) -> str:
        """Build a human-readable execution summary."""
        total = len(results)
        ok = sum(1 for r in results if r['success'])
        failed = total - ok

        if total == 1:
            # Single step: return its message directly
            return results[0]['message']

        # Multi-step summary
        lines = [f"🤖 **Agent completed {ok}/{total} steps** for: _{goal}_\n"]

        for r in results:
            icon = '✅' if r['success'] else '❌'
            lines.append(f"{icon} **Step {r['step']}** — {r['description']}")
            if r['message']:
                # Indent the step message
                for line in r['message'].split('\n'):
                    if line.strip():
                        lines.append(f"   {line}")

        if failed > 0:
            lines.append(f"\n⚠️ **{failed} step(s) failed.** Review the details above.")

        return '\n'.join(lines)
