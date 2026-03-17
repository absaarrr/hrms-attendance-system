from django.urls import path
from . import views

app_name = 'leave_management'

urlpatterns = [
    path('',                        views.leave_dashboard,    name='dashboard'),
    path('apply/',                  views.apply_leave,        name='apply'),
    path('my-leaves/',              views.my_leaves,          name='my_leaves'),
    path('cancel/<int:pk>/',        views.cancel_leave,       name='cancel'),
    path('requests/',               views.leave_requests_list,name='requests_list'),
    path('review/<int:pk>/',        views.review_leave,       name='review'),
    path('types/',                  views.leave_types,        name='leave_types'),
    path('types/add/',              views.leave_type_form,    name='leave_type_add'),
    path('types/edit/<int:pk>/',    views.leave_type_form,    name='leave_type_edit'),
    path('allocations/',            views.allocations,        name='allocations'),
    path('allocations/add/',        views.allocation_form,    name='allocation_add'),
    path('allocations/edit/<int:pk>/', views.allocation_form, name='allocation_edit'),
    path('allocations/bulk/',       views.bulk_allocate,      name='bulk_allocate'),
]
