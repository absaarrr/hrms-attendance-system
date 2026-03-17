from django.urls import path
from . import views

app_name = 'sql_console'

urlpatterns = [
    path('', views.sql_console_view, name='console'),
    path('history/', views.sql_console_history, name='history'),
]
