from django.urls import path
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from datetime import date
from . import views

app_name = 'timesheets'


@login_required
def log_today(request):
    """Redirect /timesheets/log/ → today's daily timesheet entry page."""
    return redirect('timesheets:daily', date_str=date.today().strftime('%Y-%m-%d'))


urlpatterns = [
    path('',                      views.timesheet_calendar, name='calendar'),
    path('log/',                  log_today,                name='log'),
    path('daily/<str:date_str>/', views.daily_task_view,    name='daily'),
    path('edit/<int:pk>/',        views.edit_task,          name='edit'),
    path('delete/<int:pk>/',      views.delete_task,        name='delete'),
    path('my-tasks/',             views.my_tasks,           name='my_tasks'),
    path('report/',               views.report_view,        name='report'),
    path('team/',                 views.team_report,        name='team'),
    path('api/month/',            views.api_month_data,     name='api_month'),
]