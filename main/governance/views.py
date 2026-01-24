from django.shortcuts import render, get_object_or_404
from .models import GovernanceMember

def governance_list(request):
    # Use the governance app's index template (IC-/main/governance/templates/governance/index.html)
    return render(request, 'governance/index.html')

def governance_detail(request, slug):
    # Use static template based on slug - templates are in IC-/main/governance/templates/governance/
    template_name = f'governance/{slug}.html'
    return render(request, template_name)
