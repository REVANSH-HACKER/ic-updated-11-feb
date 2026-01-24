from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('', views.api_list, name='list'),
    path('<slug:slug>/', views.api_detail, name='detail'),
]
