from django.urls import path
from . import views

app_name = 'performance_reviews'

urlpatterns = [
    path('',                    views.review_list,    name='list'),
    path('my/',                 views.my_reviews,     name='my_reviews'),
    path('create/',             views.create_review,  name='create'),
    path('edit/<int:pk>/',      views.edit_review,    name='edit'),
    path('detail/<int:pk>/',    views.review_detail,  name='detail'),
    path('export/<int:pk>/',    views.export_excel,   name='export'),
]
