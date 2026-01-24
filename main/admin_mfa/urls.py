from django.urls import path
from . import views

urlpatterns = [
    path('mfa/', views.admin_mfa_verify, name='admin_mfa_verify'),
]
