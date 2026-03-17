from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    path('',                    views.payroll_list,   name='list'),
    path('my/',                 views.my_payroll,     name='my_payroll'),
    path('create/',             views.payroll_create, name='create'),
    path('edit/<int:pk>/',      views.payroll_edit,   name='edit'),
    path('slip/<int:pk>/',      views.salary_slip,    name='slip'),
]
