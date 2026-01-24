from django.shortcuts import render
from django.http import HttpResponse

def program_list(request):
    return render(request, 'programs/index.html')

def program_detail(request, slug):
    return render(request, 'programs/detail.html', {'slug': slug})

def entrepreneurship(request):
    return render(request, 'programs/entrepreneurship.html')

def project_one_future(request):
    return render(request, 'programs/project_one_future.html')

def smart_sustainable_gaushala(request):
    return render(request, 'programs/smart_sustainable_gaushala.html')
