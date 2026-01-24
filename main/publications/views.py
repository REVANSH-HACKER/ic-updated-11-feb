from django.shortcuts import render, get_object_or_404
from .models import Publication

def publications_list(request):
    items = Publication.objects.filter(is_public=True)
    return render(request, 'publications/list.html', {'items': items})

def publications_detail(request, slug):
    item = get_object_or_404(Publication, slug=slug, is_public=True)
    return render(request, 'publications/detail.html', {'item': item})
