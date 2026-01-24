from django.shortcuts import render, get_object_or_404
from .models import TermsConditions

def terms_conditions_list(request):
    items = TermsConditions.objects.filter(is_active=True)
    return render(request, 'terms_conditions/index.html', {'items': items})

def terms_conditions_detail(request, slug):
    item = get_object_or_404(TermsConditions, slug=slug, is_active=True)
    return render(request, 'terms_conditions/detail.html', {'item': item})
