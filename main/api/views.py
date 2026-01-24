from django.shortcuts import render, get_object_or_404
from .models import Api

def api_list(request):
    items = Api.objects.filter(is_active=True)
    return render(request, 'api/list.html', {'items': items})

def api_detail(request, slug):
    item = get_object_or_404(Api, slug=slug, is_active=True)
    return render(request, 'api/detail.html', {'item': item})
