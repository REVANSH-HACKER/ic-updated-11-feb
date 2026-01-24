from django.urls import path
from . import views

app_name = 'member_directory'

urlpatterns = [
    path('', views.member_directory_list, name='list'),
    path('<slug:slug>/', views.member_directory_detail, name='detail'),
]
