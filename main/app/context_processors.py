from .models import Faq

def global_context(request):
    """Context processor to add global data to all templates"""
    return {
        'faqs': Faq.objects.all(),
        'site_name': 'IChamber - Indian Chamber of Commerce',
        'site_description': 'Connecting global opportunities with Indian innovation through comprehensive business platforms and strategic partnerships.',
        'contact_email': 'info@ichamber.org',
        'contact_phone': '+91-123-456-7890',
    }
