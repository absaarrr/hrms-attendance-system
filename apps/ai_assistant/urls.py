from django.urls import path
from . import views

app_name = 'ai_assistant'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('send/', views.send_message, name='send'),
    path('form-options/', views.get_form_options, name='form_options'),
    path('submit-form/', views.submit_form, name='submit_form'),
    path('new/', views.new_session, name='new_session'),
    path('session/<int:session_id>/', views.session_history, name='session'),
    path('reports/', views.reports_list, name='reports'),
]