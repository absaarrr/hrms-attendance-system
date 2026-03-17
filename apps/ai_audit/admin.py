from django.contrib import admin
from .models import AIActionLog


@admin.register(AIActionLog)
class AIActionLogAdmin(admin.ModelAdmin):
    list_display = ['pk', 'action_type', 'model_name', 'object_repr', 'executed_by', 'user', 'timestamp', 'reverted']
    list_filter = ['action_type', 'reverted', 'model_name']
    search_fields = ['object_repr', 'model_name', 'user__username']
    readonly_fields = ['action_type', 'model_name', 'object_id', 'object_repr',
                       'previous_state', 'new_state', 'executed_by', 'user', 'timestamp']

    def has_add_permission(self, request):
        return False
