from django.contrib import admin
from .models import Center, CenterStaff

@admin.register(Center)
class CenterAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'city', 'is_active', 'order']
    list_filter = ['country', 'is_active', 'created_at']
    search_fields = ['name', 'city', 'description']
    list_editable = ['is_active', 'order']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'country', 'name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'country', 'city')
        }),
        ('Contact Details', {
            'fields': ('address', 'phone', 'email', 'website')
        }),
        ('Content', {
            'fields': ('description', 'services_offered', 'featured_image')
        }),
        ('Display Settings', {
            'fields': ('is_active', 'order')
        })
    )

@admin.register(CenterStaff)
class CenterStaffAdmin(admin.ModelAdmin):
    list_display = ['name', 'center', 'position', 'is_active', 'order']
    list_filter = ['center', 'is_active', 'created_at']
    search_fields = ['name', 'position', 'bio']
    list_editable = ['is_active', 'order']
    ordering = ['center', 'order', 'name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('center', 'name', 'position')
        }),
        ('Contact & Profile', {
            'fields': ('email', 'phone', 'bio', 'photo')
        }),
        ('Display Settings', {
            'fields': ('is_active', 'order')
        })
    )
