from django.shortcuts import render, get_object_or_404
from .models import About

def about_list(request):
    items = About.objects.filter(is_active=True)
    return render(request, 'about/list.html', {'items': items})

def about_detail(request, slug):
    item = get_object_or_404(About, slug=slug, is_active=True)
    return render(request, 'about/detail.html', {'item': item})
