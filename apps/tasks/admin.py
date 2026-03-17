from django.contrib import admin
from .models import Task, TaskType, Priority, Severity, TaskState, TaskComment, TaskHistory


@admin.register(TaskType)
class TaskTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name']
    list_editable = ['is_active']


@admin.register(Priority)
class PriorityAdmin(admin.ModelAdmin):
    list_display = ['name', 'level', 'is_active', 'created_at']
    list_filter = ['is_active', 'level']
    list_editable = ['is_active', 'level']
    ordering = ['level']


@admin.register(Severity)
class SeverityAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active']
    list_editable = ['is_active']


@admin.register(TaskState)
class TaskStateAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'is_closed', 'is_active', 'created_at']
    list_filter = ['is_active', 'is_closed']
    list_editable = ['order', 'is_closed', 'is_active']
    ordering = ['order']


class TaskCommentInline(admin.TabularInline):
    model = TaskComment
    extra = 0
    readonly_fields = ['author', 'created_at']


class TaskHistoryInline(admin.TabularInline):
    model = TaskHistory
    extra = 0
    readonly_fields = ['changed_by', 'field_name', 'old_value', 'new_value', 'changed_at']
    can_delete = False


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = [
        'ticket_number', 'title', 'task_type', 'priority',
        'severity', 'state', 'owner', 'assigned_to',
        'created_at', 'due_date', 'is_active'
    ]
    list_filter = ['task_type', 'priority', 'severity', 'state', 'is_active']
    search_fields = ['ticket_number', 'title', 'description']
    raw_id_fields = ['owner', 'assigned_to']
    readonly_fields = ['ticket_number', 'created_at', 'updated_at']
    inlines = [TaskCommentInline, TaskHistoryInline]
    date_hierarchy = 'created_at'


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'author', 'created_at']
    raw_id_fields = ['task', 'author']


@admin.register(TaskHistory)
class TaskHistoryAdmin(admin.ModelAdmin):
    list_display = ['task', 'changed_by', 'field_name', 'old_value', 'new_value', 'changed_at']
    readonly_fields = ['task', 'changed_by', 'field_name', 'old_value', 'new_value', 'changed_at']
    raw_id_fields = ['task', 'changed_by']
