from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    # Core task views
    path('', views.task_list, name='list'),
    path('create/', views.task_create, name='create'),
    path('my/', views.my_tasks, name='my_tasks'),
    path('report/', views.task_report, name='report'),
    path('<int:pk>/', views.task_detail, name='detail'),
    path('<int:pk>/edit/', views.task_edit, name='edit'),
    path('<int:pk>/delete/', views.task_delete, name='delete'),

    # Admin config
    path('config/', views.task_config, name='config'),
    path('config/types/', views.config_task_types, name='config_types'),
    path('config/priorities/', views.config_priorities, name='config_priorities'),
    path('config/severities/', views.config_severities, name='config_severities'),
    path('config/states/', views.config_states, name='config_states'),
]
