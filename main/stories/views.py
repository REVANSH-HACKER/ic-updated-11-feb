from django.shortcuts import render, get_object_or_404
from .models import Stories

def stories_list(request):
    items = Stories.objects.filter(is_active=True)
    return render(request, 'stories/list.html', {'items': items})

def stories_detail(request, slug):
    item = get_object_or_404(Stories, slug=slug, is_active=True)
    return render(request, 'stories/detail.html', {'item': item})
