from django.urls import path
from . import views

app_name = 'help_center'

urlpatterns = [
    path('', views.help_index, name='index'),
    path('category/<slug:slug>/', views.category_view, name='category'),
    path('article/<slug:slug>/', views.article_view, name='article'),
    path('article/<slug:slug>/feedback/', views.article_feedback, name='feedback'),
    path('search/', views.search_ajax, name='search'),
]
