from django.shortcuts import render, get_object_or_404
from .models import Education

def education_list(request):
    items = Education.objects.filter(is_active=True)
    return render(request, 'education/list.html', {'items': items})

def education_detail(request, slug):
    item = get_object_or_404(Education, slug=slug, is_active=True)
    return render(request, 'education/detail.html', {'item': item})
