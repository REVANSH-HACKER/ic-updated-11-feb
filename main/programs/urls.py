from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'programs'

urlpatterns = [
    path('', RedirectView.as_view(url='/', permanent=True), name='list'),
    path('entrepreneurship/', views.entrepreneurship, name='entrepreneurship'),
    path('<slug:slug>/', views.program_detail, name='detail'),
]
