from django.shortcuts import render

def events_list(request):
    return render(request, 'events/list.html')

def events_detail(request, slug):
    return render(request, 'events/detail.html', {'slug': slug})

def gallery(request):
    return render(request, 'events/gallery.html')
