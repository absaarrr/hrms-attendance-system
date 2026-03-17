from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('mark/', views.attendance_mark, name='mark'),
    path('history/', views.attendance_history, name='history'),
    path('calendar/', views.attendance_calendar, name='calendar'),
    path('approval/', views.attendance_approval, name='approval'),
    path('approve/<int:pk>/', views.approve_attendance, name='approve'),
    path('api/events/', views.attendance_api_events, name='api_events'),
]
