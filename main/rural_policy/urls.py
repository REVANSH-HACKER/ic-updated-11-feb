from django.urls import path
from . import views

app_name = 'rural_policy'

urlpatterns = [
    path('', views.rural_policy_list, name='list'),
    path('<slug:slug>/', views.rural_policy_detail, name='detail'),
]
