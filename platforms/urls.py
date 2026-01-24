from django.urls import path
from . import views

app_name = 'platforms'

urlpatterns = [
    # Platform listing and detail
    path('', views.platform_list, name='list'),
    path('<slug:slug>/', views.platform_detail, name='detail'),

    # Platform-specific pages
    path('<slug:slug>/members/', views.platform_members, name='members'),
    path('<slug:slug>/documents/', views.platform_documents, name='documents'),

    # Document download
    path('<slug:platform_slug>/documents/<int:document_id>/download/',
         views.download_document, name='download_document'),
]
