from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Platform, PlatformMember, PlatformDocument

def platform_list(request):
    """List all active platforms"""

    # Get filter parameters
    platform_type = request.GET.get('type', '')
    search_query = request.GET.get('q', '')

    # Base queryset
    platforms = Platform.objects.filter(is_active=True)

    # Apply filters
    if platform_type:
        platforms = platforms.filter(platform_type=platform_type)

    if search_query:
        platforms = platforms.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(short_description__icontains=search_query)
        )

    # Order by featured first, then by display order
    platforms = platforms.order_by('-is_featured', 'display_order', 'name')

    # Pagination
    paginator = Paginator(platforms, 12)  # 12 platforms per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'platforms': page_obj,
        'platform_types': dict(Platform.PLATFORM_TYPES),
        'current_type': platform_type,
        'search_query': search_query,
        'page_title': 'Our Platforms',
        'page_description': 'Explore our various platforms and initiatives',
    }

    return render(request, 'platforms/list.html', context)


def platform_detail(request, slug):
    """Display detailed information about a specific platform"""

    platform = get_object_or_404(Platform, slug=slug, is_active=True)

    # Get related members
    members = platform.members.filter(is_active=True).order_by('display_order', 'name')

    # Get related documents
    documents = platform.documents.filter(is_public=True).order_by('-created_at')

    context = {
        'platform': platform,
        'members': members,
        'documents': documents,
        'page_title': platform.get_meta_title,
        'page_description': platform.get_meta_description,
        'meta_keywords': platform.meta_keywords,
    }

    return render(request, 'platforms/detail.html', context)


def platform_members(request, slug):
    """Display all members of a specific platform"""

    platform = get_object_or_404(Platform, slug=slug, is_active=True)
    members = platform.members.filter(is_active=True).order_by('display_order', 'name')

    context = {
        'platform': platform,
        'members': members,
        'page_title': f'{platform.name} - Leadership Team',
        'page_description': f'Meet the leadership team of {platform.name}',
    }

    return render(request, 'platforms/members.html', context)


def platform_documents(request, slug):
    """Display all documents of a specific platform"""

    platform = get_object_or_404(Platform, slug=slug, is_active=True)
    documents = platform.documents.filter(is_public=True).order_by('-created_at')

    context = {
        'platform': platform,
        'documents': documents,
        'page_title': f'{platform.name} - Documents',
        'page_description': f'Download documents and resources from {platform.name}',
    }

    return render(request, 'platforms/documents.html', context)


def download_document(request, platform_slug, document_id):
    """Handle document download and count"""

    document = get_object_or_404(
        PlatformDocument,
        id=document_id,
        platform__slug=platform_slug,
        platform__is_active=True,
        is_public=True
    )

    # Increment download count
    document.download_count += 1
    document.save()

    # Serve the file
    from django.http import FileResponse
    response = FileResponse(document.file, as_attachment=True)
    response['Content-Disposition'] = f'attachment; filename="{document.file.name.split("/")[-1]}"'

    return response
