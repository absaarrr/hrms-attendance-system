from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    # SQL Console must come BEFORE admin/ to avoid being swallowed by Django's admin catch-all
    path('sql-console/', include('apps.sql_console.urls', namespace='sql_console')),
    path('ai-assistant/', include('apps.ai_assistant.urls', namespace='ai_assistant')),
    path('ai-actions/', include('apps.ai_audit.urls', namespace='ai_audit')),
    path('help-center/', include('apps.help_center.urls', namespace='help_center')),
    path('timesheets/',   include('apps.timesheets.urls',   namespace='timesheets')),
    path('leaves/',       include('apps.leave_management.urls', namespace='leave_management')),
    path('payroll/',      include('apps.payroll.urls',          namespace='payroll')),
    path('performance/',  include('apps.performance_reviews.urls', namespace='performance_reviews')),
    path('notifications/',include('apps.notifications.urls',    namespace='notifications')),
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('dashboard:home'), name='root'),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
    path('employees/', include('apps.employees.urls', namespace='employees')),
    path('attendance/', include('apps.attendance.urls', namespace='attendance')),
    path('documents/', include('apps.documents.urls', namespace='documents')),
    path('tasks/', include('apps.tasks.urls', namespace='tasks')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
