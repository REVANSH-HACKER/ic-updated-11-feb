from django.shortcuts import render, get_object_or_404
from .models import Search

def search_list(request):
    items = Search.objects.filter(is_active=True)
    return render(request, 'search/list.html', {'items': items})

def search_detail(request, slug):
    item = get_object_or_404(Search, slug=slug, is_active=True)
    return render(request, 'search/detail.html', {'item': item})
