from django.urls import path
from . import views

app_name = 'media_center'

urlpatterns = [
    path('', views.media_center_list, name='list'),
    path('<slug:slug>/', views.media_center_detail, name='detail'),
]
