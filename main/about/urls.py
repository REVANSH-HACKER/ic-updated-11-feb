from django.urls import path
from . import views

app_name = 'about'

urlpatterns = [
    path('', views.about_list, name='list'),
    path('<slug:slug>/', views.about_detail, name='detail'),
]
