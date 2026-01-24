from django.contrib import admin
from .models import RuralPolicy

@admin.register(RuralPolicy)
class RuralPolicyAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}
