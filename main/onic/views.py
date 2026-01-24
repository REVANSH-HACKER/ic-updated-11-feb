from django.shortcuts import render


def home(request):
    """ONIC Home Page"""
    return render(request, 'onic/home.html')


def about(request):
    """ONIC About Page"""
    return render(request, 'onic/about.html')


def standards(request):
    """ONIC Standards Page"""
    return render(request, 'onic/standards.html')


def services(request):
    """ONIC Services Page"""
    return render(request, 'onic/services.html')


def partners(request):
    """ONIC Partners Page"""
    return render(request, 'onic/partners.html')
