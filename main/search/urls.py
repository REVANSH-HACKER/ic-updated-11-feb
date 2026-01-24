from django.urls import path
from . import views

app_name = 'search'

urlpatterns = [
    path('', views.search_list, name='list'),
    path('<slug:slug>/', views.search_detail, name='detail'),
]
