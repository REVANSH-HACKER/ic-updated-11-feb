from django.urls import path
from . import views

app_name = 'terms_conditions'

urlpatterns = [
    path('', views.terms_conditions_list, name='list'),
    path('<slug:slug>/', views.terms_conditions_detail, name='detail'),
]
