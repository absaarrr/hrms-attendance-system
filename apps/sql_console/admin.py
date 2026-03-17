from django.contrib import admin
from .models import SQLQueryLog


@admin.register(SQLQueryLog)
class SQLQueryLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'short_query', 'executed_at', 'success', 'row_count', 'execution_time_ms']
    list_filter = ['success', 'user', 'executed_at']
    search_fields = ['query_text', 'user__username']
    readonly_fields = ['user', 'query_text', 'executed_at', 'success', 'error_message', 'row_count', 'execution_time_ms']

    def short_query(self, obj):
        return obj.query_text[:80] + '…' if len(obj.query_text) > 80 else obj.query_text
    short_query.short_description = 'Query'

    def has_add_permission(self, request):
        return False  # Logs are read-only
