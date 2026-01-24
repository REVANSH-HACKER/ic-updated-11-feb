from django.shortcuts import render, get_object_or_404
from .models import MemberDirectory

def member_directory_list(request):
    items = MemberDirectory.objects.filter(is_active=True)
    return render(request, 'member_directory/list.html', {'items': items})

def member_directory_detail(request, slug):
    item = get_object_or_404(MemberDirectory, slug=slug, is_active=True)
    return render(request, 'member_directory/detail.html', {'item': item})
