from django.urls import path, include
from .views import *

app_name = 'app'

urlpatterns = [
    path('', index, name='index'),
    path('home/', index, name='home'),
    path('join-us/', joinus, name='joinus'),

    # Referral Code API
    path('api/validate-referral/', validate_referral_code, name='validate_referral_code'),
    path('demo/', demo, name='demo'),
    path('overview/', overview, name='overview'),
    path('media-room/', media_room, name='media_room'),
    path('news/', news, name='news'),
    path('press-release/', press_release, name='press_release'),
    path('partnerships/', partnerships, name='partnerships'),
    path('partnerships-alt/', partnerships_alt, name='partnerships_alt'),
    path('engagements/', engagements, name='engagements'),
    path('nutritional-security-report/', nutritional_security_report, name='nutritional_security_report'),
    path('assistive-technology-report/', assistive_technology_report, name='assistive_technology_report'),
    path('new-economy-report/', new_economy_report, name='new_economy_report'),
    path('quantum-ayurveda-report/', quantum_ayurveda_report, name='quantum_ayurveda_report'),
    path('tech-innovation-corridors/', tech_corridor_report, name='tech_corridor_report'),
    # REMOVED: REF Main page
    # path('refmain/', refmain, name='refmain'),

    # Partnership documents
    path('partnerships/documents/appreciation-letter/', partnership_appreciation_letter, name='partnership_appreciation_letter'),
    path('partnerships/documents/health-ministry-support/', partnership_health_ministry, name='partnership_health_ministry'),
    path('partnerships/documents/ima/', partnership_ima, name='partnership_ima'),
    path('partnerships/documents/maharashtra-goseva-ayog/', partnership_maharashtra, name='partnership_maharashtra'),
    path('partnerships/documents/msme-ihd/', partnership_msme_ihd, name='partnership_msme_ihd'),
    path('partnerships/documents/msme-ref/', partnership_msme_ref, name='partnership_msme_ref'),
    path('partnerships/documents/msme-ssg/', partnership_msme_ssg, name='partnership_msme_ssg'),

    # Governance member pages - handled by governance app
]
