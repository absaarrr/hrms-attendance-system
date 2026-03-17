from django.urls import path
from . import views

app_name = 'ai_audit'

urlpatterns = [
    path('', views.ai_action_logs_view, name='logs'),
    path('revert/<int:log_id>/', views.revert_action, name='revert'),
]
