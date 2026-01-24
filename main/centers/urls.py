from django.urls import path
from . import views

app_name = 'centers'

urlpatterns = [
    path('', views.centers_list, name='list'),
    path('germany/', views.germany, name='germany'),
    path('usa/', views.usa, name='usa'),
    path('singapore/', views.singapore, name='singapore'),
    path('uae/', views.uae, name='uae'),
    path('russia/', views.russia, name='russia'),
    path('<slug:slug>/', views.centers_detail, name='detail'),
]
