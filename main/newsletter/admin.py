from django.contrib import admin
from .models import NewsletterSubscriber, Newsletter, NewsletterTemplate

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'first_name', 'last_name', 'organization', 'country', 'is_active', 'confirmed', 'subscribed_at']
    list_filter = ['is_active', 'confirmed', 'country', 'subscribed_at']
    search_fields = ['email', 'first_name', 'last_name', 'organization']
    list_editable = ['is_active', 'confirmed']
    readonly_fields = ['subscribed_at', 'updated_at', 'confirmation_token']
    ordering = ['-subscribed_at']
    
    fieldsets = (
        ('Subscriber Information', {
            'fields': ('email', 'first_name', 'last_name', 'organization', 'country')
        }),
        ('Status', {
            'fields': ('is_active', 'confirmed')
        }),
        ('System Fields', {
            'fields': ('confirmation_token', 'subscribed_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_sent', 'sent_at', 'recipients_count', 'created_at']
    list_filter = ['is_sent', 'sent_at', 'created_at']
    search_fields = ['title', 'subject', 'content']
    readonly_fields = ['sent_at', 'recipients_count', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Newsletter Content', {
            'fields': ('title', 'subject', 'content', 'html_content', 'featured_image')
        }),
        ('Sending Status', {
            'fields': ('is_sent', 'sent_at', 'recipients_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(NewsletterTemplate)
class NewsletterTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['is_active']
    ordering = ['name']
