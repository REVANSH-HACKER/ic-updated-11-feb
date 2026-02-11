"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path , include
from django.views.static import serve
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.views.generic.base import TemplateView
from platforms import views as platform_views
from app import views as app_views
from centers import views as center_views
from governance import views as governance_views
from programs import views as program_views
from events import views as event_views

urlpatterns = [
    path('icham-sec-portal/', include('admin_mfa.urls')),  # Admin MFA - MUST be before admin.site.urls
    path('icham-sec-portal/', admin.site.urls),  # Hidden admin URL
    # ONIC - One Nutrition Intelligence Centre
    path('onic/', include(('onic.urls', 'onic'), namespace='onic')),
    # Include app URLs with namespace
    path('', include(('app.urls', 'app'), namespace='app')),
    # Include platforms URLs with namespace
    path('platforms/', include(('platforms.urls', 'platforms'), namespace='platforms')),
    # Include centers URLs with namespace - DISABLED: Using client folder instead
    path('centers/', include(('centers.urls', 'centers'), namespace='centers')),
    # Include governance URLs with namespace - DISABLED: Using client folder instead
    path('governance/', include(('governance.urls', 'governance'), namespace='governance')),
    # Include events URLs with namespace
    path('events/', include(('events.urls', 'events'), namespace='events')),
    # Include programs URLs with namespace
    path('programs/', include(('programs.urls', 'programs'), namespace='programs')),
    # Include authentication URLs with namespace
    path('auth/', include(('authentication.urls', 'authentication'), namespace='authentication')),
    # Homepage and main pages served from client folder
    path('', app_views.index, name='homepage'),
    # path('platforms/', ...) - handled by platforms.urls
    # path('programs/', ...) - handled by programs.urls
    # path('governance/', ...) - handled by governance.urls
    # path('events/', ...) - handled by events.urls
    # Use functional contact form from app views
    path('contact/', app_views.contact, name='contact'),
    path('contact-us/', RedirectView.as_view(pattern_name='contact', permanent=True)),
    path('about/', include('about.urls')),
    # Centers served from client folder - individual center pages already defined below
    # REMOVED: Stories, Publications, Services, Education, Member Directory, Rural Policy, Search
    # path('stories/', include('stories.urls')),
    # path('publications/', include('publications.urls')),
    # path('services/', include('services.urls')),
    # path('education/', include('education.urls')),
    # path('member-directory/', include('member_directory.urls')),
    # path('rural-policy/', include('rural_policy.urls')),
    # path('search/', include('search.urls')),
    path('terms-conditions/', include('terms_conditions.urls')),
    path('api/', include('api.urls')),
    # Nutritional Security and Assistive Technology reports (keeping these as they might have special functionality)
    path('nutritional-security-report/', app_views.nutritional_security_report, name='nutritional_security_report'),
    path('assistive-technology-report/', app_views.assistive_technology_report, name='assistive_technology_report'),
    # Redirect root-level platform URLs to canonical /platforms/ paths for SEO
    path('india-investor-hub/', RedirectView.as_view(pattern_name='platforms:investor_hub', permanent=True)),
    path('india-health-dialogue/', RedirectView.as_view(pattern_name='platforms:health_dialogue_v2', permanent=True)),
    path('rural-economic-forum/', RedirectView.as_view(pattern_name='platforms:rural_forum', permanent=True)),
    path('project-one-future/', RedirectView.as_view(pattern_name='platforms:project_future', permanent=True)),
    path('smart-sustainable-gaushala/', RedirectView.as_view(pattern_name='platforms:gaushala', permanent=True)),
    path('ref-2026-summit/', RedirectView.as_view(pattern_name='platforms:summit', permanent=True)),
    path('ref-2026/', RedirectView.as_view(pattern_name='platforms:summit', permanent=True)),
    path('ref-2026-registration/', RedirectView.as_view(pattern_name='platforms:ref_registration', permanent=True)),
    path('ref-registration/', RedirectView.as_view(pattern_name='platforms:ref_registration', permanent=True)),
    # Governance member pages - handled by governance.urls with dynamic routing
    # Centers from client folder
    path('centers/germany/', center_views.germany, name='germany_center'),
    path('centers/russia/', center_views.russia, name='russia_center'),
    path('centers/singapore/', center_views.singapore, name='singapore_center'),
    path('centers/uae/', center_views.uae, name='uae_center'),
    path('centers/usa/', center_views.usa, name='usa_center'),
    # Platform pages from client folder  
    # path('platforms/brand-india/', ...) - handled by platforms.urls
    # path('platforms/exim/', ...) - handled by platforms.urls
    # path('platforms/healthcare/', ...) - handled by platforms.urls
    # path('platforms/innovation/', ...) - handled by platforms.urls
    # path('platforms/investments/', ...) - handled by platforms.urls
    # path('platforms/sustainability/', ...) - handled by platforms.urls
    # path('platforms/technology/', ...) - handled by platforms.urls
    # Programs from client folder
    # path('programs/entrepreneurship/', ...) - handled by programs.urls
    # Events from client folder
    # path('events/gallery/', ...) - handled by events.urls
    # Partnerships from client folder
    path('partnerships/', app_views.partnerships, name='partnerships'),
    path('partnerships/partnership/', app_views.partnerships_alt, name='partnerships_alt'),
    path('partnerships/documents/appreciation-letter/', app_views.partnership_appreciation_letter, name='partnership_appreciation_letter'),
    path('partnerships/documents/health-ministry-support/', app_views.partnership_health_ministry, name='partnership_health_ministry'),
    path('partnerships/documents/ima/', app_views.partnership_ima, name='partnership_ima'),
    path('partnerships/documents/maharashtra-goseva-ayog/', app_views.partnership_maharashtra, name='partnership_maharashtra'),
    path('partnerships/documents/msme-ihd/', app_views.partnership_msme_ihd, name='partnership_msme_ihd'),
    path('partnerships/documents/msme-ref/', app_views.partnership_msme_ref, name='partnership_msme_ref'),
    path('partnerships/documents/msme-ssg/', app_views.partnership_msme_ssg, name='partnership_msme_ssg'),
    # Gallery at root level
    path('gallery/', event_views.gallery, name='gallery'),
    # Press Release from client folder
    path('press-release/', app_views.press_release, name='press_release'),
    # Additional pages
    path('demo/', app_views.demo, name='demo'),
    path('overview/', app_views.overview, name='overview'),
    path('join/', app_views.joinus, name='join'),
    path('news/', app_views.news, name='news'),
    # REMOVED: REF Main page
    # path('refmain/', app_views.refmain, name='refmain'),
    path('new-economy-report/', app_views.new_economy_report, name='new_economy_report'),
    # robots.txt
    path('robots.txt', TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
    # Sitemap handled by static files
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
