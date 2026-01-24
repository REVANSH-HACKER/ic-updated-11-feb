from django.contrib import admin
from django.utils.html import format_html
from .models import AdminOTP, AdminMFASettings, MFALoginAttempt


@admin.register(AdminMFASettings)
class AdminMFASettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'mfa_enabled', 'backup_codes_remaining', 'codes_generated_at', 'updated_at')
    list_filter = ('mfa_enabled',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('user', 'backup_codes_remaining', 'codes_generated_at', 'created_at', 'updated_at')

    # SECURITY: Never show backup_code_hashes in admin
    exclude = ('backup_code_hashes',)

    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('MFA Settings', {'fields': ('mfa_enabled',)}),
        ('Backup Codes', {
            'fields': ('backup_codes_remaining', 'codes_generated_at'),
            'description': 'Backup codes are hashed and cannot be viewed. Generate new ones if needed.'
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def backup_codes_remaining(self, obj):
        count = obj.get_remaining_codes_count()
        if count == 0:
            return format_html('<span style="color: red;">0 (Generate new codes!)</span>')
        elif count <= 2:
            return format_html('<span style="color: orange;">{}</span>', count)
        return count
    backup_codes_remaining.short_description = "Backup Codes Left"

    actions = ['enable_mfa', 'disable_mfa', 'regenerate_backup_codes']

    def enable_mfa(self, request, queryset):
        queryset.update(mfa_enabled=True)
        self.message_user(request, f"MFA enabled for {queryset.count()} user(s)")
    enable_mfa.short_description = "Enable MFA"

    def disable_mfa(self, request, queryset):
        queryset.update(mfa_enabled=False)
        self.message_user(request, f"MFA disabled for {queryset.count()} user(s)")
    disable_mfa.short_description = "Disable MFA"

    def regenerate_backup_codes(self, request, queryset):
        """Generate new backup codes - shown ONCE in message"""
        for obj in queryset:
            codes = obj.generate_backup_codes()
            # Show codes only once in success message
            self.message_user(
                request,
                f"New backup codes for {obj.user.username}: {', '.join(codes)} - SAVE THESE NOW!",
                level='WARNING'
            )
    regenerate_backup_codes.short_description = "Generate New Backup Codes (will be shown ONCE)"


@admin.register(AdminOTP)
class AdminOTPAdmin(admin.ModelAdmin):
    """OTP records - hashes only, no plain OTPs ever stored"""
    list_display = ('user', 'created_at', 'expires_at', 'is_used', 'attempts', 'ip_address')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__username', 'user__email', 'ip_address')
    readonly_fields = ('user', 'created_at', 'expires_at', 'is_used', 'attempts', 'ip_address')

    # SECURITY: Never show otp_hash or salt
    exclude = ('otp_hash', 'salt')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(MFALoginAttempt)
class MFALoginAttemptAdmin(admin.ModelAdmin):
    """Security audit log - read only"""
    list_display = ('user', 'attempt_type', 'was_successful_display', 'ip_address', 'created_at')
    list_filter = ('was_successful', 'attempt_type', 'created_at')
    search_fields = ('user__username', 'user__email', 'ip_address')
    readonly_fields = ('user', 'ip_address', 'user_agent', 'attempt_type', 'was_successful', 'failure_reason', 'created_at')
    ordering = ['-created_at']
    list_per_page = 50

    def was_successful_display(self, obj):
        if obj.was_successful:
            return format_html('<span style="color: green;">✓ Success</span>')
        return format_html('<span style="color: red;">✗ Failed: {}</span>', obj.failure_reason or 'Unknown')
    was_successful_display.short_description = "Result"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        # Only superuser can delete audit logs
        return request.user.is_superuser
