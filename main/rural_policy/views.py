from django.shortcuts import render, get_object_or_404
from .models import RuralPolicy

def rural_policy_list(request):
    items = RuralPolicy.objects.filter(is_active=True)
    return render(request, 'rural_policy/list.html', {'items': items})

def rural_policy_detail(request, slug):
    item = get_object_or_404(RuralPolicy, slug=slug, is_active=True)
    return render(request, 'rural_policy/detail.html', {'item': item})
