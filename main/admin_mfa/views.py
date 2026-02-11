from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from .models import AdminOTP, AdminMFASettings, MFALoginAttempt


def get_client_ip(request):
    """Get real client IP (handles proxies)"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def get_device_fingerprint(request):
    """Generate device fingerprint from browser characteristics"""
    import hashlib
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    accept = request.META.get('HTTP_ACCEPT', '')
    accept_lang = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
    data = f"{user_agent}:{accept}:{accept_lang}"
    return hashlib.sha256(data.encode()).hexdigest()[:64]


def send_otp_email(user, otp):
    """Send OTP via email using MS Graph API"""
    try:
        from core.graph_email import send_email_via_graph
        from django.conf import settings
        sender = getattr(settings, 'MS_SYSTEM_EMAIL', '') or getattr(settings, 'MS_CONTACT_EMAIL', '')
        if not sender:
            print("[MFA] No sender email configured")
            return False
        subject = "India Chamber Admin - Login Verification Code"
        body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 500px; margin: 0 auto;">
            <h2 style="color: #1e3a5f;">Admin Login Verification</h2>
            <p>Your one-time verification code is:</p>
            <div style="background: #f1f5f9; padding: 20px; text-align: center; margin: 20px 0; border-radius: 8px;">
                <span style="font-size: 32px; letter-spacing: 8px; font-weight: bold; color: #1e3a5f;">{otp}</span>
            </div>
            <p style="color: #64748b; font-size: 14px;">
                <strong>This code expires in 5 minutes.</strong><br>
                Do not share this code with anyone.<br>
                If you didn't request this, secure your account immediately.
            </p>
        </div>
        """
        return send_email_via_graph(sender, user.email, subject, body)
    except Exception as e:
        print(f"[MFA] Error sending OTP email: {e}")
        return False


@csrf_protect
@never_cache
@require_http_methods(["GET", "POST"])
def admin_mfa_verify(request):
    """
    MFA verification page - HARDENED implementation
    - No codes in response
    - IP and device fingerprint validation
    - Rate limited with progressive lockout
    - All attempts logged
    - Session hijacking protection
    """
    # Check if user is in MFA pending state
    pending_user_id = request.session.get('mfa_pending_user_id')
    if not pending_user_id:
        return redirect('/icham-sec-portal/login/')

    # SECURITY: Validate IP hasn't changed (session hijacking protection)
    current_ip = get_client_ip(request)
    session_ip = request.session.get('mfa_ip')
    if session_ip and session_ip != current_ip:
        # IP changed - abort and force new login
        request.session.flush()
        return redirect('/icham-sec-portal/login/?error=ip_mismatch')

    # SECURITY: Validate device fingerprint
    current_fp = get_device_fingerprint(request)
    session_fp = request.session.get('mfa_device_fp')
    if session_fp and session_fp != current_fp:
        # Device fingerprint changed - possible attack
        request.session.flush()
        return redirect('/icham-sec-portal/login/?error=device_mismatch')

    from django.contrib.auth import get_user_model
    User = get_user_model()

    try:
        user = User.objects.get(pk=pending_user_id)
    except User.DoesNotExist:
        request.session.flush()
        return redirect('/icham-sec-portal/login/')

    ip = current_ip
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    device_fp = current_fp
    error = None
    info = None

    if request.method == 'POST':
        action = request.POST.get('action', 'verify')

        # VERIFY OTP
        if action == 'verify':
            otp_input = request.POST.get('otp', '').strip()

            if not otp_input:
                error = "Please enter the OTP code."
            elif len(otp_input) != 6 or not otp_input.isdigit():
                error = "OTP must be exactly 6 digits."
                MFALoginAttempt.log(user, ip, user_agent, 'otp', False, 'Invalid format')
            else:
                # Verify OTP with IP and device fingerprint validation
                success, err_msg = AdminOTP.verify_otp(user, otp_input, ip, device_fp)

                if success:
                    # Success - complete login
                    MFALoginAttempt.log(user, ip, user_agent, 'otp', True)
                    # Clear pending state
                    del request.session['mfa_pending_user_id']
                    # Mark session as MFA verified and bind to IP/device
                    request.session['mfa_verified'] = True
                    request.session['mfa_ip'] = ip  # Bind to IP for session hijacking protection
                    request.session['mfa_device_fp'] = device_fp  # Bind to device
                    # Complete Django authentication
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    messages.success(request, 'Verification successful! Welcome to Admin Panel.')
                    return redirect('/icham-sec-portal/')
                else:
                    error = err_msg
                    MFALoginAttempt.log(user, ip, user_agent, 'otp', False, err_msg)

        # VERIFY BACKUP CODE
        elif action == 'backup':
            backup_code = request.POST.get('backup_code', '').strip()

            if not backup_code:
                error = "Please enter a backup code."
            else:
                mfa_settings = AdminMFASettings.get_or_create_for_user(user)
                success, remaining = mfa_settings.verify_backup_code(backup_code)

                if success:
                    MFALoginAttempt.log(user, ip, user_agent, 'backup', True)
                    # Clear pending state
                    del request.session['mfa_pending_user_id']
                    # Mark session as MFA verified and bind to IP/device
                    request.session['mfa_verified'] = True
                    request.session['mfa_ip'] = ip  # Session hijacking protection
                    request.session['mfa_device_fp'] = device_fp  # Device binding
                    # Complete Django authentication
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')

                    if remaining <= 2:
                        messages.warning(request, f'Verified with backup code. WARNING: Only {remaining} backup codes remaining!')
                    else:
                        messages.info(request, f'Verified with backup code. {remaining} codes remaining.')
                    return redirect('/icham-sec-portal/')
                else:
                    error = "Invalid backup code."
                    MFALoginAttempt.log(user, ip, user_agent, 'backup', False, 'Invalid code')

        # RESEND OTP
        elif action == 'resend':
            otp, err = AdminOTP.generate_otp(user, ip, device_fp)

            if otp:
                if send_otp_email(user, otp):
                    info = "New verification code sent to your email."
                    MFALoginAttempt.log(user, ip, user_agent, 'resend', True)
                else:
                    error = "Failed to send email. Please try again."
                    MFALoginAttempt.log(user, ip, user_agent, 'resend', False, 'Email failed')
            else:
                error = err
                MFALoginAttempt.log(user, ip, user_agent, 'resend', False, err)

    # Mask email for display
    email = user.email
    if '@' in email:
        local, domain = email.split('@')
        if len(local) > 3:
            masked_email = f"{local[:2]}***@{domain}"
        else:
            masked_email = f"{local[0]}***@{domain}"
    else:
        masked_email = "***"

    mfa_settings = AdminMFASettings.get_or_create_for_user(user)

    return render(request, 'admin_mfa/verify.html', {
        'masked_email': masked_email,
        'error': error,
        'info': info,
        'has_backup_codes': mfa_settings.get_remaining_codes_count() > 0,
    })
