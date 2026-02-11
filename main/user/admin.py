from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import USER

# Register USER model with admin
@admin.register(USER)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'email_verified', 'organization')
    list_filter = ('is_staff', 'is_superuser', 'email_verified', 'phone_verified', 'is_admin')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'organization')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Additional Information', {
            'fields': ('profile_pic', 'mobile', 'email_verified', 'phone_verified', 'is_admin', 
                      'country', 'area_of_interest', 'organization', 'position_in_org', 'Address')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
        ('Additional Information', {
            'classes': ('wide',),
            'fields': ('first_name', 'last_name', 'mobile', 'country', 'area_of_interest', 
                      'organization', 'position_in_org', 'Address')
        }),
    )
