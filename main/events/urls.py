from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.events_list, name='list'),
    path('gallery/', views.gallery, name='gallery'),
    path('<slug:slug>/', views.events_detail, name='detail'),
]
