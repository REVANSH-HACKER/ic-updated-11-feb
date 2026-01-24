from django.shortcuts import render, get_object_or_404
from .models import MediaItem

def media_center_list(request):
    items = MediaItem.objects.filter(is_active=True)
    return render(request, 'media_center/list.html', {'items': items})

def media_center_detail(request, slug):
    item = get_object_or_404(MediaItem, slug=slug, is_active=True)
    return render(request, 'media_center/detail.html', {'item': item})
