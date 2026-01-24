from django.urls import path
from . import views

app_name = 'publications'

urlpatterns = [
    path('', views.publications_list, name='list'),
    path('<slug:slug>/', views.publications_detail, name='detail'),
]
