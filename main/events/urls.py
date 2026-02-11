from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'events'

urlpatterns = [
    path('', RedirectView.as_view(url='/', permanent=True), name='list'),
    path('gallery/', RedirectView.as_view(url='/gallery/', permanent=True), name='gallery'),
    path('<slug:slug>/', views.events_detail, name='detail'),
]
