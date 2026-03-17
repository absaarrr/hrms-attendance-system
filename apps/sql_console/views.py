import re
import time
from functools import wraps

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import connection, OperationalError, ProgrammingError

from .forms import SQLQueryForm
from .models import SQLQueryLog
from apps.accounts.models import UserProfile


# ─── Blocked keywords (case-insensitive, whole-word match) ────────────────────
BLOCKED_KEYWORDS = [
    r'\bDELETE\b',
    r'\bUPDATE\b',
    r'\bINSERT\b',
    r'\bDROP\b',
    r'\bALTER\b',
    r'\bTRUNCATE\b',
    r'\bCREATE\b',
    r'\bREPLACE\b',
    r'\bGRANT\b',
    r'\bREVOKE\b',
    r'\bATTACH\b',
    r'\bDETACH\b',
    r'\bPRAGMA\b',
    r'\bEXEC\b',
    r'\bEXECUTE\b',
    r'\bCALL\b',
    r'\b--\b',          # SQL comment injection
    r'/\*',             # Block comment injection
]

MAX_ROWS = 500   # Hard cap on returned rows
MAX_QUERY_LENGTH = 4000


# ─── Decorator ────────────────────────────────────────────────────────────────

def admin_only(view_func):
    """Allow only authenticated admin/superuser users."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        is_admin = request.user.is_superuser
        if not is_admin:
            try:
                is_admin = request.user.profile.role == 'admin'
            except UserProfile.DoesNotExist:
                is_admin = False
        if not is_admin:
            messages.error(request, 'Access denied. SQL Console is for Admins only.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ─── Security helpers ─────────────────────────────────────────────────────────

def validate_query(query: str):
    """
    Returns (is_valid: bool, error_message: str | None).
    Only SELECT statements pass through.
    """
    stripped = query.strip()

    if not stripped:
        return False, 'Query cannot be empty.'

    if len(stripped) > MAX_QUERY_LENGTH:
        return False, f'Query too long (max {MAX_QUERY_LENGTH} characters).'

    # Must start with SELECT
    if not re.match(r'^\s*SELECT\b', stripped, re.IGNORECASE):
        return False, 'Only SELECT queries are allowed.'

    # Check for blocked keywords anywhere in query
    for pattern in BLOCKED_KEYWORDS:
        if re.search(pattern, stripped, re.IGNORECASE):
            matched = re.search(pattern, stripped, re.IGNORECASE).group()
            return False, f'Blocked keyword detected: "{matched}". Only SELECT queries are permitted.'

    # Block multiple statements (semicolon mid-query)
    # Allow trailing semicolon, block mid-query ones
    inner = stripped.rstrip(';').rstrip()
    if ';' in inner:
        return False, 'Multiple SQL statements are not allowed.'

    return True, None


def get_available_tables():
    """Return list of table names available in the database."""
    try:
        with connection.cursor() as cursor:
            tables = connection.introspection.table_names(cursor)
        return sorted(tables)
    except Exception:
        return []


# ─── View ─────────────────────────────────────────────────────────────────────

@login_required
@admin_only
def sql_console_view(request):
    form = SQLQueryForm()
    columns = []
    rows = []
    error = None
    query_executed = None
    execution_time = None
    row_count = 0
    was_truncated = False

    # Last 10 queries by this user
    query_history = SQLQueryLog.objects.filter(
        user=request.user
    ).order_by('-executed_at')[:10]

    available_tables = get_available_tables()

    if request.method == 'POST':
        form = SQLQueryForm(request.POST)
        if form.is_valid():
            raw_query = form.cleaned_data['query'].strip()
            query_executed = raw_query

            # Step 1: Validate
            is_valid, validation_error = validate_query(raw_query)

            if not is_valid:
                error = validation_error
                SQLQueryLog.objects.create(
                    user=request.user,
                    query_text=raw_query,
                    success=False,
                    error_message=f'[BLOCKED] {validation_error}',
                )
            else:
                # Step 2: Execute inside a read-only savepoint
                start_time = time.perf_counter()
                try:
                    with connection.cursor() as cursor:
                        # Use savepoint so even if something slips through, it rolls back
                        cursor.execute('SAVEPOINT sql_console_sp')
                        try:
                            cursor.execute(raw_query)
                            raw_rows = cursor.fetchmany(MAX_ROWS + 1)
                            if len(raw_rows) > MAX_ROWS:
                                raw_rows = raw_rows[:MAX_ROWS]
                                was_truncated = True
                            columns = [desc[0] for desc in cursor.description] if cursor.description else []
                            rows = raw_rows
                            row_count = len(rows)
                        finally:
                            cursor.execute('ROLLBACK TO SAVEPOINT sql_console_sp')
                            cursor.execute('RELEASE SAVEPOINT sql_console_sp')

                    elapsed = (time.perf_counter() - start_time) * 1000
                    execution_time = round(elapsed, 2)

                    SQLQueryLog.objects.create(
                        user=request.user,
                        query_text=raw_query,
                        success=True,
                        row_count=row_count,
                        execution_time_ms=execution_time,
                    )

                except (OperationalError, ProgrammingError) as e:
                    elapsed = (time.perf_counter() - start_time) * 1000
                    execution_time = round(elapsed, 2)
                    error = str(e)
                    SQLQueryLog.objects.create(
                        user=request.user,
                        query_text=raw_query,
                        success=False,
                        error_message=error,
                    )
                except Exception as e:
                    error = f'Unexpected error: {str(e)}'
                    SQLQueryLog.objects.create(
                        user=request.user,
                        query_text=raw_query,
                        success=False,
                        error_message=error,
                    )

            # Refresh history after execution
            query_history = SQLQueryLog.objects.filter(
                user=request.user
            ).order_by('-executed_at')[:10]

    return render(request, 'sql_console/sql_console.html', {
        'form': form,
        'columns': columns,
        'rows': rows,
        'error': error,
        'query_executed': query_executed,
        'execution_time': execution_time,
        'row_count': row_count,
        'was_truncated': was_truncated,
        'max_rows': MAX_ROWS,
        'query_history': query_history,
        'available_tables': available_tables,
    })


@login_required
@admin_only
def sql_console_history(request):
    """Full query log — admin only."""
    logs = SQLQueryLog.objects.select_related('user').order_by('-executed_at')[:200]
    return render(request, 'sql_console/sql_console_history.html', {
        'logs': logs,
    })
