from django.contrib import admin
from .models import Platform, PlatformFeature, REFSummit, REFRegistration

@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ['name', 'platform_type', 'is_active', 'order', 'created_at']
    list_filter = ['platform_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['is_active', 'order']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'platform_type', 'description')
        }),
        ('Content', {
            'fields': ('detailed_content', 'featured_image', 'logo')
        }),
        ('Contact & Links', {
            'fields': ('website_url', 'contact_email')
        }),
        ('Display Settings', {
            'fields': ('is_active', 'order')
        })
    )

@admin.register(PlatformFeature)
class PlatformFeatureAdmin(admin.ModelAdmin):
    list_display = ['title', 'platform', 'order']
    list_filter = ['platform']
    search_fields = ['title', 'description']
    list_editable = ['order']
    ordering = ['platform', 'order']

@admin.register(REFSummit)
class REFSummitAdmin(admin.ModelAdmin):
    list_display = ['title', 'year', 'date_from', 'date_to', 'registration_open']
    list_filter = ['year', 'registration_open', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['registration_open']
    ordering = ['-year']
    
    fieldsets = (
        (None, {
            'fields': ('title', 'year', 'description')
        }),
        ('Event Details', {
            'fields': ('date_from', 'date_to', 'venue', 'agenda', 'featured_image')
        }),
        ('Registration', {
            'fields': ('registration_open', 'registration_deadline')
        })
    )

@admin.register(REFRegistration)
class REFRegistrationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'organization', 'payment_mode', 'payment_done', 'summit', 'created_at']
    list_filter = ['summit', 'country', 'accommodation_needed', 'payment_mode', 'created_at']
    search_fields = ['full_name', 'email', 'organization', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('full_name', 'email', 'phone', 'country')
        }),
        ('Professional Information', {
            'fields': ('organization', 'position', 'area_of_interest')
        }),
        ('Event Requirements', {
            'fields': ('dietary_requirements', 'accommodation_needed')
        }),
        ('Payment Information', {
            'fields': ('payment_mode', 'payment_done', 'payment_notes'),
            'description': 'Track payment details for this registration. Payment is handled manually for international transactions.'
        }),
        ('Registration Details', {
            'fields': ('summit', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
