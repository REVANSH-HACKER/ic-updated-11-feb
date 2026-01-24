from django.shortcuts import render, get_object_or_404
from .models import Contact

def contact_list(request):
    items = Contact.objects.filter(is_active=True)
    return render(request, 'contact/list.html', {'items': items})

def contact_detail(request, slug):
    item = get_object_or_404(Contact, slug=slug, is_active=True)
    return render(request, 'contact/detail.html', {'item': item})
