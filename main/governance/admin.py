from django.contrib import admin
from .models import GovernanceMember, GovernanceDocument

@admin.register(GovernanceMember)
class GovernanceMemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'order', 'is_active', 'created_at']
    list_filter = ['position', 'is_active', 'created_at']
    search_fields = ['name', 'position', 'bio', 'title']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'position', 'title')
        }),
        ('Profile Content', {
            'fields': ('bio', 'education', 'experience', 'achievements', 'profile_image')
        }),
        ('Contact Information', {
            'fields': ('email', 'linkedin_url', 'twitter_url')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        })
    )

@admin.register(GovernanceDocument)
class GovernanceDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_type', 'published_date', 'version', 'is_public']
    list_filter = ['document_type', 'is_public', 'published_date', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['is_public']
    ordering = ['-published_date']
    
    fieldsets = (
        (None, {
            'fields': ('title', 'document_type', 'description')
        }),
        ('File & Version', {
            'fields': ('file', 'version')
        }),
        ('Publication Settings', {
            'fields': ('published_date', 'is_public')
        })
    )
