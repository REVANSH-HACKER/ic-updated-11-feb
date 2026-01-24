from django.urls import path
from . import views

app_name = 'governance'

urlpatterns = [
    path('', views.governance_list, name='list'),
    path('<slug:slug>/', views.governance_detail, name='detail'),
]
