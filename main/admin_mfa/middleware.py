from django.shortcuts import redirect
from django.urls import reverse
from .models import AdminOTP, AdminMFASettings
import hashlib


def get_client_ip(request):
    """Get real client IP (handles proxies)"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def get_device_fingerprint(request):
    """Generate device fingerprint from User-Agent + Accept headers"""
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    accept = request.META.get('HTTP_ACCEPT', '')
    accept_lang = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
    # Create hash of browser characteristics
    data = f"{user_agent}:{accept}:{accept_lang}"
    return hashlib.sha256(data.encode()).hexdigest()[:64]


class AdminMFAMiddleware:
    """
    SECURITY: Enforce MFA for ALL admin users - NO BYPASS
    After password login, ALWAYS redirects to OTP verification.
    Validates IP consistency to prevent session hijacking.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only check admin URLs
        if request.path.startswith('/icham-sec-portal/'):
            # Skip MFA page itself, login page, and static/jsi18n
            skip_paths = [
                '/icham-sec-portal/mfa/',
                '/icham-sec-portal/login/',
                '/icham-sec-portal/jsi18n/',
            ]
            if request.path in skip_paths or request.path.startswith('/icham-sec-portal/static/'):
                return self.get_response(request)

            # If user authenticated and is staff
            if request.user.is_authenticated and request.user.is_staff:
                # Check if MFA is pending
                if request.session.get('mfa_pending_user_id'):
                    return redirect('admin_mfa_verify')

                # CRITICAL: Check if this is a fresh login needing MFA
                if not request.session.get('mfa_verified'):
                    # ALWAYS enforce MFA for admin users - NO BYPASS
                    mfa_settings = AdminMFASettings.get_or_create_for_user(request.user)
                    # Force MFA enabled
                    if not mfa_settings.mfa_enabled:
                        mfa_settings.mfa_enabled = True
                        mfa_settings.save()

                    ip_address = get_client_ip(request)
                    device_fp = get_device_fingerprint(request)

                    # Generate and send OTP (returns tuple: (otp, error))
                    otp, error = AdminOTP.generate_otp(
                        request.user,
                        ip_address,
                        device_fp
                    )

                    if otp:
                        # Try to send email
                        try:
                            from .views import send_otp_email
                            send_otp_email(request.user, otp)
                        except Exception as e:
                            print(f"[MFA] Failed to send OTP: {e}")
                            pass  # Continue anyway, user can resend

                    # Set pending state BEFORE logout
                    request.session['mfa_pending_user_id'] = request.user.pk
                    request.session['mfa_ip'] = ip_address  # Bind session to IP
                    request.session['mfa_device_fp'] = device_fp  # Bind session to device

                    # Log user out temporarily (they must verify OTP to continue)
                    from django.contrib.auth import logout
                    logout(request)

                    # Restore pending state after logout
                    request.session['mfa_pending_user_id'] = request.user.pk
                    request.session['mfa_ip'] = ip_address
                    request.session['mfa_device_fp'] = device_fp

                    return redirect('admin_mfa_verify')
                else:
                    # MFA verified - validate IP hasn't changed (session hijacking protection)
                    current_ip = get_client_ip(request)
                    session_ip = request.session.get('mfa_ip')
                    if session_ip and session_ip != current_ip:
                        # IP changed - possible session hijacking, force re-auth
                        from django.contrib.auth import logout
                        from django.contrib import messages
                        messages.error(request, 'Session invalidated due to IP change.')
                        logout(request)
                        return redirect('/icham-sec-portal/login/')

        response = self.get_response(request)
        return response
