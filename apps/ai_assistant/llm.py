"""
LLM integration layer.

Supports:
  - OpenAI API (set OPENAI_API_KEY in .env)
  - Ollama local (set OLLAMA_BASE_URL in settings)
  - Fallback rule-based intent parser (no API key needed)

Priority: OpenAI → Ollama → Rule-based fallback
"""
import json
import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# ─── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an intelligent HR assistant for an HRMS system.
Your job is to understand HR-related user messages and convert them into structured JSON.

Available intents:
- get_employees          → list employees (filter by dept, status, name)
- get_employee_detail    → get one employee's details
- get_absent_today       → who is absent/present today
- get_attendance_summary → attendance stats for a period
- create_employee        → add new employee (requires: first_name, last_name, department)
- update_employee        → modify employee fields
- assign_task            → assign task to employee
- create_task            → create a new task/ticket
- get_tasks              → list tasks (filter by state, assignee)
- generate_report        → generate a downloadable analytics report (CSV/Excel/Chart)
- get_workload           → show employee workload distribution
- get_department_stats   → stats per department
- get_low_attendance     → employees with attendance below threshold
- get_today_summary      → today's attendance snapshot
- get_new_joiners        → recently joined employees
- get_task_stats         → task completion statistics
- unknown                → cannot understand

ALWAYS respond with ONLY valid JSON in this exact format:
{
  "intent": "<intent_name>",
  "data": { <relevant fields> },
  "missing": [<list of required but missing fields>],
  "follow_up": "<question to ask if missing fields exist, else empty string>",
  "natural_response": "<friendly human response for query intents>"
}

For report intents, use data.report_type from: attendance, workload, department, task_completion
For period use: today, weekly, monthly, yearly

Examples:
User: "Who is absent today?"
→ {"intent":"get_absent_today","data":{},"missing":[],"follow_up":"","natural_response":""}

User: "Add employee Rahul Sharma in IT"
→ {"intent":"create_employee","data":{"first_name":"Rahul","last_name":"Sharma","department":"IT"},"missing":[],"follow_up":"","natural_response":""}

User: "Create ticket for server outage"
→ {"intent":"create_task","data":{"title":"Server Outage"},"missing":["assigned_to"],"follow_up":"Who should this ticket be assigned to?","natural_response":""}

User: "Generate attendance report for this month"
→ {"intent":"generate_report","data":{"report_type":"attendance","period":"monthly"},"missing":[],"follow_up":"","natural_response":""}
"""


# ─── Main parse function ────────────────────────────────────────────────────────

def parse_intent(user_message: str, conversation_history: list = None) -> dict:
    """
    Parse user message into structured intent dict.
    Tries OpenAI → Ollama → rule-based fallback.
    """
    # Try OpenAI
    openai_key = getattr(settings, 'OPENAI_API_KEY', '') or ''
    if openai_key and openai_key != 'your-openai-key-here':
        result = _call_openai(user_message, conversation_history or [], openai_key)
        if result:
            return result

    # Try Ollama
    ollama_url = getattr(settings, 'OLLAMA_BASE_URL', '')
    if ollama_url:
        result = _call_ollama(user_message, conversation_history or [], ollama_url)
        if result:
            return result

    # Fallback to rule-based parser
    return _rule_based_parse(user_message)


def _call_openai(message: str, history: list, api_key: str) -> dict | None:
    """Call OpenAI Chat Completions API."""
    try:
        import urllib.request
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for h in history[-6:]:  # last 3 turns
            messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        messages.append({"role": "user", "content": message})

        payload = json.dumps({
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 400,
        }).encode()

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
            content = data['choices'][0]['message']['content'].strip()
            return _safe_json_parse(content)
    except Exception as e:
        logger.warning(f"OpenAI call failed: {e}")
        return None


def _call_ollama(message: str, history: list, base_url: str) -> dict | None:
    """Call Ollama local API."""
    try:
        import urllib.request
        prompt = SYSTEM_PROMPT + f"\n\nUser: {message}\nRespond with JSON only:"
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
            return _safe_json_parse(content)
    except Exception as e:
        logger.warning(f"Ollama call failed: {e}")
        return None


def _safe_json_parse(text: str) -> dict | None:
    """Extract JSON from LLM response, stripping markdown code fences."""
    # Strip ```json ... ``` fences
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        # Try to find JSON object in text
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass
    return None


# ─── Rule-based fallback ────────────────────────────────────────────────────────

def _rule_based_parse(message: str) -> dict:
    """
    Robust keyword + regex based intent classifier.
    Handles natural variations, typos, and mixed-case input.
    """
    msg = message.lower().strip()
    # Remove common filler words that confuse matching
    msg_clean = re.sub(r'\b(please|kindly|can you|could you|i want to|i need to|help me|lets|let me)\b', '', msg).strip()

    def _result(intent, data=None, missing=None, follow_up=''):
        return {
            'intent': intent,
            'data': data or {},
            'missing': missing or [],
            'follow_up': follow_up,
            'natural_response': '',
        }

    # ── Follow-up context continuation ──────────────────────────────────────
    # When services.py passes "[Continue intent: X] ..." we directly inject
    # the user reply into the pending data instead of re-parsing blindly
    cont_match = re.match(r'\[Continue intent: (\w+)\]\s*(?:Previous data: (.+?)\.)?\s*User reply: (.+)', message, re.IGNORECASE)
    if cont_match:
        intent = cont_match.group(1)
        prev_raw = cont_match.group(2) or ''
        user_reply = cont_match.group(3).strip()

        # Rebuild data dict from "key: value, key: value" string
        data = {}
        if prev_raw:
            for part in prev_raw.split(','):
                part = part.strip()
                if ':' in part:
                    k, v = part.split(':', 1)
                    data[k.strip()] = v.strip()

        # Inject the user reply into the first missing field
        if intent == 'create_employee':
            if 'first_name' not in data or not data.get('first_name'):
                parts = user_reply.strip().split()
                data['first_name'] = parts[0].title()
                if len(parts) > 1:
                    data['last_name'] = ' '.join(parts[1:]).title()
            elif 'last_name' not in data or not data.get('last_name'):
                data['last_name'] = user_reply.title()
            elif 'department' not in data or not data.get('department'):
                data['department'] = user_reply.title()
            missing = [f for f in ['first_name', 'last_name', 'department'] if not data.get(f)]
            if missing:
                fq = {'first_name': "What is the employee's full name?",
                      'last_name': "What is the last name?",
                      'department': "Which department?"}
                return _result(intent, data, missing, fq.get(missing[0], ''))
            return _result(intent, data)

        elif intent == 'create_task':
            if 'title' not in data or not data.get('title'):
                data['title'] = user_reply.title()
                return _result(intent, data, ['assigned_to'], 'Who should this task be assigned to?')
            elif 'assigned_to' not in data or not data.get('assigned_to'):
                data['assigned_to'] = user_reply.title()
            return _result(intent, data)

        elif intent == 'assign_task':
            if 'title' not in data or not data.get('title'):
                data['title'] = user_reply.title()
                return _result(intent, data, ['assigned_to'], 'Who should this task be assigned to?')
            elif 'assigned_to' not in data or not data.get('assigned_to'):
                data['assigned_to'] = user_reply.title()
            return _result(intent, data)

        # Generic fallback: put reply as a hint
        data['_user_reply'] = user_reply
        return _result(intent, data)

    # ── Report intents ────────────────────────────────────────────────────────
    # NOTE: check for create/add/new BEFORE checking report, so "add task" doesn't
    # get swallowed as a "task completion report"
    report_words = ['report', 'analytics', 'export', 'chart', 'graph', 'download', 'generate']
    is_create_action = bool(re.search(r'\b(create|add|new|open|raise|make)\b', msg_clean))
    if any(w in msg_clean for w in report_words) and not is_create_action:
        if any(w in msg_clean for w in ['workload', 'work load', 'who is busy', 'busy']):
            period = _detect_period(msg_clean)
            return _result('generate_report', {'report_type': 'workload', 'period': period})
        if any(w in msg_clean for w in ['attendance', 'present', 'absent']):
            period = _detect_period(msg_clean)
            return _result('generate_report', {'report_type': 'attendance', 'period': period})
        if any(w in msg_clean for w in ['department', 'dept', 'team']):
            return _result('generate_report', {'report_type': 'department', 'period': 'monthly'})
        if any(w in msg_clean for w in ['task', 'ticket', 'completion']):
            return _result('generate_report', {'report_type': 'task_completion', 'period': 'monthly'})
        # Generic report with name detected
        person_match = re.search(r'(?:for|of)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)', message, re.IGNORECASE)
        if person_match:
            return _result('generate_report', {'report_type': 'workload', 'period': 'monthly',
                                               'person': person_match.group(1).title()})
        return _result('generate_report', {'report_type': 'attendance', 'period': 'monthly'})

    # ── Absent / present queries ──────────────────────────────────────────────
    if any(w in msg_clean for w in ['absent', 'who is absent', 'not present', 'missing today']):
        return _result('get_absent_today', {'status': 'absent'})
    if any(w in msg_clean for w in ['who is present', 'present today', 'who came today', 'who is in today']):
        return _result('get_absent_today', {'status': 'present'})

    # ── Attendance summary ────────────────────────────────────────────────────
    if any(w in msg_clean for w in ['attendance', 'attendance summary', 'attendance record', 'show attendance']):
        period = _detect_period(msg_clean)
        return _result('get_attendance_summary', {'period': period})

    # ── Low attendance analytics ──────────────────────────────────────────────
    if any(w in msg_clean for w in ['low attendance', 'lowest attendance', 'below 80', 'poor attendance', 'irregular']):
        return _result('get_low_attendance', {'threshold': 0.8})

    # ── Today summary ────────────────────────────────────────────────────────
    if any(w in msg_clean for w in ["today summary", "today's summary", 'daily summary', 'what is happening today', 'overview today', 'today overview']):
        return _result('get_today_summary')

    # ── Create employee ───────────────────────────────────────────────────────
    create_emp_triggers = ['add employee', 'create employee', 'new employee', 'hire employee',
                           'onboard', 'add new employee', 'register employee', 'add a employee',
                           'add an employee', 'add staff', 'add member']
    if any(t in msg_clean for t in create_emp_triggers) or (
        re.search(r'\b(add|create|new|hire|register)\b', msg_clean) and
        re.search(r'\b(employee|staff|member|person|user)\b', msg_clean)
    ):
        data = {}
        # Try to extract name: "add employee John Doe", "add employee named John"
        name_patterns = [
            r'(?:add|create|hire|register|onboard)\s+(?:employee|staff|member|person)?\s*(?:named?|called)?\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)',
            r'(?:employee|staff|member)\s+(?:named?|called)?\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)',
            r'name\s*(?:is|=|:)?\s*([A-Za-z]+(?:\s+[A-Za-z]+)?)',
        ]
        for pat in name_patterns:
            m = re.search(pat, message, re.IGNORECASE)
            if m:
                raw_name = m.group(1).strip()
                # Skip department/role words accidentally matched
                skip_words = {'in', 'at', 'for', 'the', 'a', 'an', 'department', 'dept', 'team'}
                parts = [p for p in raw_name.split() if p.lower() not in skip_words]
                if parts:
                    data['first_name'] = parts[0].title()
                    if len(parts) > 1:
                        data['last_name'] = ' '.join(parts[1:]).title()
                break

        # Extract department
        dept_patterns = [
            r'(?:in|at|for|to|into)\s+(?:the\s+)?([A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(?:dept|department|team|division)',
            r'(?:dept|department|team|division)\s*(?:is|=|:)?\s*([A-Za-z]+(?:\s+[A-Za-z]+)?)',
            r'(?:in|at|for)\s+([A-Za-z]+)\s*$',
        ]
        for pat in dept_patterns:
            m = re.search(pat, message, re.IGNORECASE)
            if m:
                dept_val = m.group(1).strip()
                skip = {'the', 'a', 'an', 'our', 'this', 'that'}
                if dept_val.lower() not in skip:
                    data['department'] = dept_val.title()
                break

        missing = [f for f in ['first_name', 'last_name', 'department'] if not data.get(f)]
        follow_up = ''
        if 'first_name' not in data:
            follow_up = "What is the employee's full name? (first and last name)"
        elif 'last_name' not in data:
            follow_up = f"What is {data['first_name']}'s last name?"
        elif 'department' not in data:
            follow_up = f"Which department should {data['first_name']} {data.get('last_name', '')} be added to?"
        return _result('create_employee', data, missing, follow_up)

    # ── Update employee ───────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['update employee', 'change department', 'move employee', 'transfer employee', 'change role']):
        data = {}
        emp_match = re.search(r'(?:employee|emp)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)', message, re.IGNORECASE)
        if emp_match:
            data['name'] = emp_match.group(1).title()
        dept_match = re.search(r'(?:to|into)\s+([A-Za-z]+)\s+(?:dept|department)?', message, re.IGNORECASE)
        if dept_match:
            data['department'] = dept_match.group(1).title()
        return _result('update_employee', data)

    # ── Assign task (existing task → assign to someone) ───────────────────────
    # Only match PURE assign intents — not "create task ... and assign to"
    assign_triggers = ['assign task', 'assign ticket', 'assign tkt']
    assign_pattern = re.search(
        r'^assign\s+(?:task|ticket|tkt)?\s*([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)?)\s+to\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)',
        msg_clean, re.IGNORECASE
    )
    if assign_pattern or (any(t in msg_clean for t in assign_triggers) and not _has_create_verb):
        data = {}
        if assign_pattern:
            data['title'] = assign_pattern.group(1).strip().title()
            data['assigned_to'] = assign_pattern.group(2).strip().title()
        else:
            to_match = re.search(r'assign\s+(?:task|ticket)?\s*(.+?)\s+to\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)', msg_clean)
            if to_match:
                data['title'] = to_match.group(1).strip().title()
                data['assigned_to'] = to_match.group(2).strip().title()

        missing = []
        follow_up = ''
        if not data.get('title'):
            missing.append('title')
            follow_up = 'Which task or ticket should be assigned?'
        elif not data.get('assigned_to'):
            missing.append('assigned_to')
            follow_up = f"Who should task **{data['title']}** be assigned to?"
        return _result('assign_task', data, missing, follow_up)

    # ── Create task ───────────────────────────────────────────────────────────
    create_task_triggers = [
        'create task', 'new task', 'create ticket', 'new ticket',
        'open ticket', 'raise ticket', 'add task', 'add ticket',
        'make task', 'make ticket', 'create a task', 'create a ticket',
        'add a task', 'add a ticket',
    ]
    # Also catch bare "task" or "ticket" with a create verb anywhere in message
    _has_create_verb = bool(re.search(r'\b(create|add|new|open|raise|make)\b', msg_clean))
    _has_task_noun   = bool(re.search(r'\b(task|ticket)\b', msg_clean))

    if any(t in msg_clean for t in create_task_triggers) or (_has_create_verb and _has_task_noun):
        data = {}

        # Extract title — stop at "and assign", "assigned to", "for", etc.
        title_patterns = [
            # "add task SIT and assign to afsar" → SIT
            r'(?:create|add|new|open|raise|make)\s+(?:a\s+)?(?:task|ticket)\s+(?:named?|called|titled?)?\s*([A-Za-z0-9\-_]+(?:\s+[A-Za-z0-9\-_]+)??)(?:\s+(?:and\s+)?(?:assign|for|to|with)\b|$)',
            # "create task for server outage" → server outage
            r'(?:create|add|new|open|raise|make)\s+(?:a\s+)?(?:task|ticket)\s+(?:for\s+)?(.+?)(?:\s+(?:and\s+)?(?:assign|assigned)\b|$)',
        ]
        for pat in title_patterns:
            m = re.search(pat, message, re.IGNORECASE)
            if m:
                title_raw = m.group(1).strip()
                title_raw = re.sub(r'\s*(and\s+)?(assign|assigned).*$', '', title_raw, flags=re.IGNORECASE).strip()
                if title_raw and title_raw.lower() not in ('a', 'the', 'an'):
                    data['title'] = title_raw.title()
                break

        # Check "and assign to X" or "assign to X" inline
        assign_inline = re.search(
            r'(?:and\s+)?assign(?:\s+to)?\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)',
            message, re.IGNORECASE
        )
        if assign_inline:
            candidate = assign_inline.group(1).strip()
            # Don't capture leftover words like "task", "ticket"
            if candidate.lower() not in ('task', 'ticket', 'a', 'the'):
                data['assigned_to'] = candidate.title()

        # Always return create_task so the form card shows — title/assignee pre-filled if found
        return _result('create_task', data)

    # ── Get tasks ────────────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['list task', 'show task', 'all task', 'my task', 'open task', 'pending task', 'list ticket', 'show ticket']):
        data = {}
        state_match = re.search(r'\b(open|closed|pending|in progress|resolved)\b', msg_clean)
        if state_match:
            data['state'] = state_match.group(1)
        person_match = re.search(r'(?:assigned to|for)\s+([A-Za-z]+)', msg_clean)
        if person_match:
            data['assigned_to'] = person_match.group(1).title()
        return _result('get_tasks', data)

    # ── Workload ──────────────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['workload', 'who is busy', 'most tasks', 'task distribution',
                                     'work distribution', 'number of task', 'tasks assigned']):
        return _result('get_workload')

    # ── Department stats ──────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['department stat', 'dept stat', 'department performance',
                                     'department report', 'dept report', 'team stat']):
        return _result('get_department_stats')

    # ── Employee list ─────────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['list employee', 'show employee', 'all employee',
                                     'employees in', 'how many employee', 'show all employee',
                                     'employee list', 'team member']):
        data = {}
        dept_match = re.search(r'(?:in|from)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)\s*(?:dept|department|team)?', message, re.IGNORECASE)
        if dept_match:
            data['department'] = dept_match.group(1).strip().title()
        return _result('get_employees', data)

    # ── Employee detail ───────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['who is', 'details of', 'profile of', 'info of', 'tell me about',
                                     'find employee', 'search employee', 'employee info']):
        m = re.search(r'(?:who is|details of|profile of|info of|tell me about|find|search)\s+(?:employee\s+)?([A-Za-z]+(?:\s+[A-Za-z]+)?)', message, re.IGNORECASE)
        if m:
            return _result('get_employee_detail', {'name': m.group(1).title()})

    # ── New joiners ───────────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['new joiner', 'new hire', 'recently joined', 'newly joined', 'joined this month', 'new employee this month']):
        return _result('get_new_joiners', {'days': 30})

    # ── Task stats ────────────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['task stat', 'task statistics', 'task completion stat', 'overdue task', 'overdue ticket']):
        return _result('get_task_stats', {'days': 30})

    return _result('unknown')


def _detect_period(msg: str) -> str:
    """Extract time period from message."""
    if any(w in msg for w in ['today', 'this day']):
        return 'today'
    if any(w in msg for w in ['week', 'last 7', '7 day']):
        return 'weekly'
    if any(w in msg for w in ['year', 'annual', 'yearly', 'this year']):
        return 'yearly'
    return 'monthly'  # default


# Patch: inject timesheet intent patterns into the rule-based parser
# This extends _rule_based_parse without modifying the original function.
# The timesheet intents are handled in tools.py via the router.
_ORIGINAL_RULE_BASED = _rule_based_parse

def _rule_based_parse(message: str) -> dict:
    """Extended rule-based parser with timesheet support."""
    import re as _re

    # Run original parser first — if it returns a known non-unknown intent, keep it
    result = _ORIGINAL_RULE_BASED(message)
    if result.get('intent') != 'unknown':
        return result

    msg_clean = message.lower().strip()

    def _res(intent, data=None):
        return {
            'intent': intent,
            'data': data or {},
            'missing': [],
            'follow_up': '',
            'natural_response': '',
        }

    # ── Timesheet / Daily task queries ──────────────────────────────────────
    _ts_triggers = ['timesheet', 'daily task', 'task update', 'task report', 'work log',
                    'hours worked', 'hours today', 'hours this week', 'worked today',
                    'task summary', 'daily update', 'daily log']
    if any(t in msg_clean for t in _ts_triggers):
        period = 'week' if any(w in msg_clean for w in ['week', 'this week', 'weekly']) else 'today'
        date_m = _re.search(r'(\d{4}-\d{2}-\d{2})', message)
        if date_m:
            return _res('get_daily_tasks', {'date': date_m.group(1)})
        return _res('get_daily_tasks', {'period': period})

    # ── Top workers / productivity ─────────────────────────────────────────
    if any(t in msg_clean for t in ['who worked most', 'most hours', 'top worker',
                                     'hardest worker', 'highest hours', 'most productive',
                                     'worked most hours']):
        period = 'week' if any(w in msg_clean for w in ['week', 'weekly']) else 'today'
        return _res('get_top_workers', {'period': period})

    # ── Active projects ────────────────────────────────────────────────────
    if any(t in msg_clean for t in ['active project', 'which project', 'projects today',
                                     'project workload', 'ongoing project']):
        return _res('get_active_projects', {})

    return result


# ── v2 intent patches ────────────────────────────────────────────────────────
# Extend SYSTEM_PROMPT intents list (for LLM-based parsing awareness)
SYSTEM_PROMPT += """
Additional v2 intents:
- send_timesheet_reminders → find employees without timesheets today and notify them
- create_notification      → send a notification to a specific user
- semantic_search          → search across employees, tasks, documents
- assign_supervisor        → set a supervisor for employees
- assign_department        → move employee to a different department
- create_multiple_employees → bulk-create multiple employees at once
"""
