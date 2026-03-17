from django.contrib import admin
from django.utils.html import format_html
from .models import FAQCategory, FAQArticle, ArticleFeedback


@admin.register(FAQCategory)
class FAQCategoryAdmin(admin.ModelAdmin):
    list_display  = ['name', 'icon', 'order', 'article_count_display', 'is_active']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

    def article_count_display(self, obj):
        return obj.article_count
    article_count_display.short_description = 'Articles'


class ArticleFeedbackInline(admin.TabularInline):
    model  = ArticleFeedback
    extra  = 0
    readonly_fields = ['user', 'helpful', 'created_at']
    can_delete = False


@admin.register(FAQArticle)
class FAQArticleAdmin(admin.ModelAdmin):
    list_display   = ['title', 'category', 'is_published', 'is_featured',
                      'view_count', 'role_badge', 'updated_at']
    list_editable  = ['is_published', 'is_featured']
    list_filter    = ['category', 'is_published', 'is_featured',
                      'role_admin', 'role_hr', 'role_supervisor', 'role_employee']
    search_fields  = ['title', 'short_answer', 'content']
    prepopulated_fields = {'slug': ('title',)}
    inlines        = [ArticleFeedbackInline]
    fieldsets = [
        ('Content', {
            'fields': ['category', 'title', 'slug', 'short_answer', 'content']
        }),
        ('Role Permissions', {
            'fields': ['role_admin', 'role_hr', 'role_supervisor', 'role_employee'],
            'classes': ['collapse'],
        }),
        ('Settings', {
            'fields': ['is_published', 'is_featured', 'order'],
            'classes': ['collapse'],
        }),
    ]

    def role_badge(self, obj):
        badges = []
        if obj.role_admin:      badges.append('<span style="background:#1e293b;color:#fff;padding:1px 6px;border-radius:4px;font-size:0.7rem;">Admin</span>')
        if obj.role_hr:         badges.append('<span style="background:#2563eb;color:#fff;padding:1px 6px;border-radius:4px;font-size:0.7rem;">HR</span>')
        if obj.role_supervisor: badges.append('<span style="background:#7c3aed;color:#fff;padding:1px 6px;border-radius:4px;font-size:0.7rem;">Supervisor</span>')
        if obj.role_employee:   badges.append('<span style="background:#059669;color:#fff;padding:1px 6px;border-radius:4px;font-size:0.7rem;">Employee</span>')
        return format_html(' '.join(badges)) if badges else '—'
    role_badge.short_description = 'Roles'
    role_badge.allow_tags = True


@admin.register(ArticleFeedback)
class ArticleFeedbackAdmin(admin.ModelAdmin):
    list_display  = ['article', 'user', 'helpful', 'created_at']
    list_filter   = ['helpful']
    readonly_fields = ['article', 'user', 'helpful', 'created_at']
