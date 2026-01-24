from django.contrib import admin
from .models import Event, EventRegistration, EventGallery

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_type', 'start_date', 'status', 'is_featured']
    list_filter = ['event_type', 'status', 'is_featured', 'registration_required', 'is_online', 'start_date']
    search_fields = ['title', 'description', 'venue']
    list_editable = ['status', 'is_featured']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-start_date']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'event_type', 'description', 'detailed_agenda')
        }),
        ('Date & Venue', {
            'fields': ('start_date', 'end_date', 'venue', 'address', 'is_online', 'meeting_link')
        }),
        ('Registration', {
            'fields': ('registration_required', 'registration_deadline', 'max_participants')
        }),
        ('Contact & Media', {
            'fields': ('contact_email', 'contact_phone', 'featured_image')
        }),
        ('Display Settings', {
            'fields': ('status', 'is_featured', 'order')
        })
    )

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'event', 'organization', 'confirmed', 'attended', 'registration_date']
    list_filter = ['event', 'confirmed', 'attended', 'country', 'registration_date']
    search_fields = ['full_name', 'email', 'organization']
    list_editable = ['confirmed', 'attended']
    readonly_fields = ['registration_date']
    ordering = ['-registration_date']

@admin.register(EventGallery)
class EventGalleryAdmin(admin.ModelAdmin):
    list_display = ['title', 'event', 'order', 'created_at']
    list_filter = ['event', 'created_at']
    search_fields = ['title', 'caption']
    list_editable = ['order']
    ordering = ['event', 'order']
