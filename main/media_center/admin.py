from django.contrib import admin
from .models import MediaItem, MediaGallery, MediaGalleryImage

@admin.register(MediaItem)
class MediaItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'media_type', 'author', 'published_date', 'is_featured', 'is_active', 'views_count']
    list_filter = ['media_type', 'is_featured', 'is_active', 'published_date', 'created_at']
    search_fields = ['title', 'summary', 'content', 'author']
    list_editable = ['is_featured', 'is_active']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-published_date']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'media_type', 'summary', 'content')
        }),
        ('Media Files', {
            'fields': ('featured_image', 'video_url', 'audio_file', 'document_file')
        }),
        ('Attribution', {
            'fields': ('author', 'source', 'external_url')
        }),
        ('Publication Settings', {
            'fields': ('published_date', 'is_featured', 'is_active', 'order')
        })
    )

@admin.register(MediaGallery)
class MediaGalleryAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_at']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-created_at']

@admin.register(MediaGalleryImage)
class MediaGalleryImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'gallery', 'order', 'created_at']
    list_filter = ['gallery', 'created_at']
    search_fields = ['title', 'caption']
    list_editable = ['order']
    ordering = ['gallery', 'order']
