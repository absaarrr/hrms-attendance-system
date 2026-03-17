"""
Agent Planner
=============
Converts a user's natural language goal into an ordered list of tool steps.

Architecture:
  - Uses LLM if available (OpenAI / Ollama) for complex multi-step goals
  - Falls back to a fast rule-based classifier for single and common patterns
  - Returns a structured Plan object that the executor can iterate over

A Plan is:
{
    "goal":        str,           # original user message
    "is_multi_step": bool,        # True if multiple tools needed
    "steps": [
        {
            "step":       int,    # 1-based index
            "tool":       str,    # tool name matching tools.py router
            "parameters": dict,   # pre-extracted parameters
            "depends_on": list,   # step numbers this step needs results from
            "description": str,   # human-readable step description
        },
        ...
    ],
    "raw_intent": dict,           # original intent_data from llm.py (preserved)
}
"""
import json
import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# ── Multi-step trigger patterns ────────────────────────────────────────────────
# If a message matches these patterns, we attempt multi-step planning.
MULTI_STEP_PATTERNS = [
    r'\band\b.*\bassign\b',
    r'\band\b.*\bnotif\b',
    r'\band\b.*\bcreate\b',
    r'\band\b.*\bsend\b',
    r'\badd .+? and\b',
    r'\bcreate .+? then\b',
    r'\bmultiple\b',
    r'\bbulk\b',
    r'\bfor (all|each|every)\b',
    r'\bremind (all|every|employees)\b',
    r'\btimesheet.*(remind|reminder|reminders)\b',
    r'\breminders.*(timesheet|today)\b',
    r'\bsend.*(reminder|remind)\b',
    r'\b(remind|reminder).*(employee|team|staff)\b',
    r'\bonboard\b',
    r'\bsetup .+? (and|then)\b',
]

# ── Planner system prompt ──────────────────────────────────────────────────────
PLANNER_SYSTEM_PROMPT = """You are an HRMS task planner. Convert user requests into ordered step-by-step execution plans.

Available tools:
- get_employees(department?, name?) → list employees
- get_employee_detail(name) → single employee info
- get_absent_today(status?) → absent/present employees
- get_attendance_summary(period?) → attendance stats
- create_employee(first_name, last_name, department) → create employee
- update_employee(name, department?, role?) → update employee
- create_task(title, description?, assigned_to?) → create task/ticket
- assign_task(title, assigned_to) → assign existing task
- get_tasks(state?, assigned_to?) → list tasks
- create_timesheet_entry(task, hours, date?) → log timesheet
- send_timesheet_reminders() → notify employees without timesheets today
- create_notification(user, message, action_url?) → send notification
- generate_report(report_type, period?) → generate analytics report
- semantic_search(query, model?) → search across HRMS data
- get_workload() → task distribution
- get_today_summary() → today's attendance snapshot

ALWAYS respond with ONLY valid JSON in this exact format:
{
  "goal": "<user's goal>",
  "is_multi_step": true/false,
  "steps": [
    {
      "step": 1,
      "tool": "<tool_name>",
      "parameters": { <key:value pairs> },
      "depends_on": [],
      "description": "<one line description>"
    }
  ]
}

Rules:
- depends_on lists step numbers whose OUTPUT this step needs (e.g. employee IDs from step 1 needed in step 2 → depends_on: [1])
- Keep steps minimal — don't add unnecessary steps
- Use the exact tool names listed above
- For "add X employees and assign tasks", that is always multi_step: true
"""


def create_plan(user_message: str, intent_data: dict, conversation_history: list = None) -> dict:
    """
    Main entry point. Returns a Plan dict.

    Strategy:
      1. Check if message is likely multi-step (pattern matching)
      2. If multi-step: try LLM planner → fall back to rule-based multi-step builder
      3. If single-step: wrap the existing intent_data into a single-step plan
    """
    is_multi = _is_multi_step(user_message)

    if is_multi:
        # Try LLM planner first
        plan = _llm_plan(user_message, conversation_history or [])
        if plan and plan.get('steps'):
            plan['raw_intent'] = intent_data
            logger.info(f"[Planner] LLM multi-step plan: {len(plan['steps'])} steps")
            return plan

        # Fall back to rule-based multi-step
        plan = _rule_based_multi_step(user_message, intent_data)
        if plan:
            plan['raw_intent'] = intent_data
            logger.info(f"[Planner] Rule-based multi-step plan: {len(plan['steps'])} steps")
            return plan

    # Default: single-step plan wrapping the existing intent
    return _single_step_plan(user_message, intent_data)


# ── LLM planner ────────────────────────────────────────────────────────────────

def _llm_plan(message: str, history: list) -> dict | None:
    """Ask LLM to produce a multi-step plan."""
    openai_key = getattr(settings, 'OPENAI_API_KEY', '') or ''
    if openai_key and openai_key != 'your-openai-key-here':
        return _openai_plan(message, history, openai_key)

    ollama_url = getattr(settings, 'OLLAMA_BASE_URL', '')
    if ollama_url:
        return _ollama_plan(message, ollama_url)

    return None


def _openai_plan(message: str, history: list, api_key: str) -> dict | None:
    try:
        import urllib.request
        messages = [{"role": "system", "content": PLANNER_SYSTEM_PROMPT}]
        for h in history[-4:]:
            messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        messages.append({"role": "user", "content": message})

        payload = json.dumps({
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "temperature": 0.0,
            "max_tokens": 600,
        }).encode()

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read())
            content = data['choices'][0]['message']['content'].strip()
            return _parse_plan_json(content)
    except Exception as e:
        logger.warning(f"[Planner] OpenAI plan failed: {e}")
        return None


def _ollama_plan(message: str, base_url: str) -> dict | None:
    try:
        import urllib.request
        prompt = PLANNER_SYSTEM_PROMPT + f"\n\nUser request: {message}\n\nJSON plan:"
        payload = json.dumps({
            "model": getattr(settings, 'OLLAMA_MODEL', 'llama3'),
            "prompt": prompt,
            "stream": False,
        }).encode()

        req = urllib.request.Request(
            f"{base_url.rstrip('/')}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            content = data.get('response', '').strip()
            return _parse_plan_json(content)
    except Exception as e:
        logger.warning(f"[Planner] Ollama plan failed: {e}")
        return None


def _parse_plan_json(text: str) -> dict | None:
    """Extract and validate plan JSON from LLM response."""
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text).strip()
    try:
        data = json.loads(text)
        if 'steps' in data and isinstance(data['steps'], list):
            return data
    except Exception:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
                if 'steps' in data:
                    return data
            except Exception:
                pass
    return None


# ── Rule-based multi-step builder ──────────────────────────────────────────────

def _rule_based_multi_step(message: str, intent_data: dict) -> dict | None:
    """
    Builds multi-step plans for common HRMS compound commands without LLM.
    Returns None if no compound pattern matches.
    """
    msg = message.lower()
    data = intent_data.get('data', {})

    # ── Pattern: "add/create employees AND assign task/onboard" ───────────────
    if (re.search(r'\b(add|create|hire)\b', msg) and
            re.search(r'\b(employee|intern|staff)\b', msg) and
            re.search(r'\b(assign|task|onboard)\b', msg)):

        count_match = re.search(r'\b(\d+|one|two|three|four|five|ten)\b', msg)
        count = _word_to_num(count_match.group(1)) if count_match else 1

        dept_match = re.search(r'(?:in|to|into)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)\s*(?:dept|department|team)?', message, re.IGNORECASE)
        dept = dept_match.group(1).strip().title() if dept_match else data.get('department', '')

        sup_match = re.search(r'(?:under|reporting to|supervisor)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)', message, re.IGNORECASE)
        supervisor = sup_match.group(1).strip().title() if sup_match else ''

        task_match = re.search(r'(?:assign|create)\s+(?:an?\s+)?(?:onboarding\s+)?(?:task\s+)?(?:called\s+|named\s+)?["\']?([A-Za-z][A-Za-z0-9\s]+?)["\']?\s*(?:task|ticket)?(?:\s+to\s+them)?', message, re.IGNORECASE)
        task_name = task_match.group(1).strip().title() if task_match else 'Onboarding'

        steps = [
            {
                "step": 1,
                "tool": "create_multiple_employees",
                "parameters": {"count": count, "department": dept, "supervisor": supervisor},
                "depends_on": [],
                "description": f"Create {count} employee(s) in {dept} department",
            },
            {
                "step": 2,
                "tool": "create_task",
                "parameters": {"title": task_name, "description": f"Onboarding task for new {dept} team members"},
                "depends_on": [],
                "description": f"Create '{task_name}' task",
            },
            {
                "step": 3,
                "tool": "assign_task",
                "parameters": {"title": task_name, "assigned_to_memory": "employee_ids"},
                "depends_on": [1, 2],
                "description": "Assign task to newly created employees",
            },
            {
                "step": 4,
                "tool": "create_notification",
                "parameters": {"message": f"Welcome! You have been assigned the '{task_name}' onboarding task.", "users_from_memory": "employee_ids"},
                "depends_on": [1],
                "description": "Send welcome notifications to new employees",
            },
        ]
        if supervisor:
            steps.insert(1, {
                "step": 2,
                "tool": "assign_supervisor",
                "parameters": {"supervisor": supervisor, "employees_from_memory": "employee_ids"},
                "depends_on": [1],
                "description": f"Assign supervisor '{supervisor}' to new employees",
            })
            # Renumber
            for i, s in enumerate(steps):
                s["step"] = i + 1

        return {"goal": message, "is_multi_step": True, "steps": steps}

    # ── Pattern: "send timesheet reminders" ───────────────────────────────────
    if re.search(r'\b(remind|reminder|notify|send)\b', msg) and re.search(r'\btimesheet\b', msg):
        return {
            "goal": message,
            "is_multi_step": False,
            "steps": [
                {
                    "step": 1,
                    "tool": "send_timesheet_reminders",
                    "parameters": {},
                    "depends_on": [],
                    "description": "Find employees without timesheets today and send reminders",
                }
            ],
        }

    # ── Pattern: "notify X that Y" ─────────────────────────────────────────────
    notif_match = re.search(
        r'(?:notify|tell|inform|remind)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(?:that|about|of)?\s*(.+)',
        message, re.IGNORECASE
    )
    if notif_match:
        recipient = notif_match.group(1).strip().title()
        msg_text = notif_match.group(2).strip()
        return {
            "goal": message,
            "is_multi_step": False,
            "steps": [
                {
                    "step": 1,
                    "tool": "create_notification",
                    "parameters": {"recipient_name": recipient, "message": msg_text},
                    "depends_on": [],
                    "description": f"Send notification to {recipient}",
                }
            ],
        }

    return None


# ── Single-step plan wrapper ───────────────────────────────────────────────────

def _single_step_plan(message: str, intent_data: dict) -> dict:
    """Wrap a single intent_data as a 1-step plan."""
    intent = intent_data.get('intent', 'unknown')
    data = intent_data.get('data', {})

    # Map intent names to tool names (most are identical, a few differ)
    tool_map = {
        'get_absent_today':       'get_absent_today',
        'get_attendance_summary': 'get_attendance_summary',
        'get_employees':          'get_employees',
        'get_employee_detail':    'get_employee_detail',
        'create_employee':        'create_employee',
        'update_employee':        'update_employee',
        'create_task':            'create_task',
        'assign_task':            'assign_task',
        'get_tasks':              'get_tasks',
        'generate_report':        'trigger_report',
        'get_workload':           'get_workload',
        'get_department_stats':   'get_department_stats',
        'get_low_attendance':     'get_low_attendance',
        'get_today_summary':      'get_today_summary',
        'get_new_joiners':        'get_new_joiners',
        'get_task_stats':         'get_task_stats',
        'get_daily_tasks':        'get_daily_tasks',
        'get_top_workers':        'get_top_workers',
        'get_active_projects':    'get_active_projects',
        'unknown':                'unknown',
    }

    tool = tool_map.get(intent, intent)
    return {
        "goal": message,
        "is_multi_step": False,
        "steps": [
            {
                "step": 1,
                "tool": tool,
                "parameters": data,
                "depends_on": [],
                "description": f"Execute {intent}",
            }
        ],
        "raw_intent": intent_data,
    }


# ── Utilities ──────────────────────────────────────────────────────────────────

def _is_multi_step(message: str) -> bool:
    """Check if a message likely requires multi-step execution."""
    msg = message.lower()
    return any(re.search(p, msg) for p in MULTI_STEP_PATTERNS)


def _word_to_num(word: str) -> int:
    """Convert word number to integer."""
    mapping = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4,
        'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
        'nine': 9, 'ten': 10,
    }
    if word.isdigit():
        return int(word)
    return mapping.get(word.lower(), 1)
