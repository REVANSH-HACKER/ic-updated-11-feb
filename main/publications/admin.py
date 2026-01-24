from django.contrib import admin
from .models import Publication, PublicationCategory

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ['title', 'publication_type', 'author', 'published_date', 'is_featured', 'is_public', 'download_count']
    list_filter = ['publication_type', 'is_featured', 'is_public', 'published_date', 'created_at']
    search_fields = ['title', 'description', 'author', 'co_authors', 'tags']
    list_editable = ['is_featured', 'is_public']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-published_date']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'publication_type', 'description', 'abstract')
        }),
        ('Authors', {
            'fields': ('author', 'co_authors')
        }),
        ('Publication Files', {
            'fields': ('cover_image', 'file', 'file_size', 'page_count')
        }),
        ('Publication Details', {
            'fields': ('published_date', 'version', 'isbn', 'doi')
        }),
        ('Settings', {
            'fields': ('is_featured', 'is_public', 'tags')
        })
    )

@admin.register(PublicationCategory)
class PublicationCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'name']
