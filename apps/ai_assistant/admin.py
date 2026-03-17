from django.contrib import admin
from .models import ChatSession, ChatMessage, AIReport


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'created_at', 'updated_at']
    raw_id_fields = ['user']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session', 'role', 'short_content', 'intent', 'created_at']
    list_filter = ['role', 'intent']

    def short_content(self, obj):
        return obj.content[:80]
    short_content.short_description = 'Content'


@admin.register(AIReport)
class AIReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'report_type', 'period_label', 'generated_by', 'created_at']
    list_filter = ['report_type']
    raw_id_fields = ['generated_by']
