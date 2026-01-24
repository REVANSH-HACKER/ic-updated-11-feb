from django.shortcuts import render

def centers_list(request):
    return render(request, 'centers/usa.html')

def centers_detail(request, slug):
    return render(request, 'centers/detail.html', {'slug': slug})

def germany(request):
    return render(request, 'centers/coming_soon.html')

def usa(request):
    return render(request, 'centers/usa.html')

def singapore(request):
    return render(request, 'centers/coming_soon.html')

def uae(request):
    return render(request, 'centers/coming_soon.html')

def russia(request):
    return render(request, 'centers/coming_soon.html')
