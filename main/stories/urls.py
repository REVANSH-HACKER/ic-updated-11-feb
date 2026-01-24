from django.urls import path
from . import views

app_name = 'stories'

urlpatterns = [
    path('', views.stories_list, name='list'),
    path('<slug:slug>/', views.stories_detail, name='detail'),
]
