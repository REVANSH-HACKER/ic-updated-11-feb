from django.urls import path
from . import views

app_name = 'onic'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('standards/', views.standards, name='standards'),
    path('services/', views.services, name='services'),
    path('partners/', views.partners, name='partners'),
]
