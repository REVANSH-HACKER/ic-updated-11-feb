from django.contrib import admin
from .models import PasswordResetOTP, LoginAttempt, EmailVerification

# User model is already registered in Users app

@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(admin.ModelAdmin):
    list_display = ('user', 'otp_code', 'created_at', 'expires_at', 'is_used')
    list_filter = ('is_used', 'created_at')
    readonly_fields = ('otp_code', 'created_at', 'expires_at')
    search_fields = ('user__username', 'user__email')

@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ('email', 'ip_address', 'timestamp', 'success')
    list_filter = ('success', 'timestamp')
    readonly_fields = ('email', 'ip_address', 'timestamp', 'success')
    search_fields = ('email', 'ip_address')

@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'token', 'created_at', 'expires_at', 'is_verified')
    list_filter = ('is_verified', 'created_at')
    readonly_fields = ('token', 'created_at', 'expires_at')
    search_fields = ('user__username', 'user__email', 'token')
