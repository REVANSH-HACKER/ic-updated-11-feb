from django.shortcuts import render, get_object_or_404
from .models import Services

def services_list(request):
    items = Services.objects.filter(is_active=True)
    return render(request, 'services/list.html', {'items': items})

def services_detail(request, slug):
    item = get_object_or_404(Services, slug=slug, is_active=True)
    return render(request, 'services/detail.html', {'item': item})
