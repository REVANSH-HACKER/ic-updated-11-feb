from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'platforms'

urlpatterns = [
    path('', views.index, name='list'),
    path('india-investor-hub/', views.investor_hub, name='investor_hub'),
    path('india-health-dialogue-v2/', views.health_dialogue_v2, name='health_dialogue_v2'),
    path('rural-economic-forum/', views.rural_forum, name='rural_forum'),
    path('project-one-future/', views.project_future, name='project_future'),
    # SSG Removed - redirect to homepage
    path('smart-sustainable-gaushala/', RedirectView.as_view(url='/', permanent=True), name='gaushala'),
    path('ref-2026-summit/', views.summit, name='summit'),
    path('ref-2025-summit/', views.ref_2025_summit, name='ref_2025_summit'),
    path('ref-2024-summit/', views.ref_2024_summit, name='ref_2024_summit'),
    path('ref-2026-registration/', views.ref_registration, name='ref_registration'),
    path('sustainability/', views.sustainability, name='sustainability'),
    path('brand-india/', views.brand_india, name='brand_india'),
    path('innovation/', views.innovation, name='innovation'),
    path('investments/', views.investments, name='investments'),
    path('technology/', views.technology, name='technology'),
    path('global-trade/', views.global_trade, name='global_trade'),
]