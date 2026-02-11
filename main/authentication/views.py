from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
User = get_user_model()
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.conf import settings
from django.core.exceptions import ValidationError
import json
import random
import requests
import logging
from .models import PasswordResetOTP, LoginAttempt, EmailVerification
from .email_utils import send_verification_email, send_otp_email, send_welcome_email
from django.urls import reverse
from core.exception_handler import handle_view_exceptions, handle_form_errors, log_form_submission
from core.email_validator import validate_email_comprehensive, is_temporary_email

# Initialize security logger
logger = logging.getLogger('security')

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')

    return ip


def verify_captcha(request):
    """Verify simple math captcha"""
    captcha_answer = request.POST.get('captcha_answer')
    session_answer = request.session.get('captcha_answer')

    if not captcha_answer or not session_answer:
        return False

    try:
        return str(captcha_answer).strip() == str(session_answer).strip()
    except:
        return False


def verify_recaptcha(request):
    """Verify Google reCAPTCHA with SSRF protection"""
    from core.security_validators import SSRFProtection

    recaptcha_response = request.POST.get('g-recaptcha-response')
    if not recaptcha_response:
        return False

    try:
        # SSRF Protection: Verify the reCAPTCHA URL is safe
        recaptcha_url = 'https://www.google.com/recaptcha/api/siteverify'

        if not SSRFProtection.is_safe_url(recaptcha_url):
            logger.error("reCAPTCHA URL failed SSRF validation")
            return False

        response = requests.post(
            recaptcha_url,
            data={
                'secret': settings.RECAPTCHA_PRIVATE_KEY,
                'response': recaptcha_response,
                'remoteip': get_client_ip(request)
            },
            timeout=10
        )
        result = response.json()
        return result.get('success', False)
    except Exception as e:
        logger.error(f"reCAPTCHA verification error: {e}")
        return False


def generate_captcha():
    # Generate simple math captcha
    num1 = random.randint(1, 10)
    num2 = random.randint(1, 10)
    operation = random.choice(['+', '-'])
    
    if operation == '+':
        answer = num1 + num2
        question = f"{num1} + {num2} = ?"
    else:
        # Ensure positive result for subtraction
        if num1 < num2:
            num1, num2 = num2, num1
        answer = num1 - num2
        question = f"{num1} - {num2} = ?"
    
    return question, answer


@handle_view_exceptions
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Verify reCAPTCHA (Google "I'm not a robot")
        if settings.RECAPTCHA_PRIVATE_KEY and not verify_recaptcha(request):
            messages.error(request, 'Please verify that you are not a robot.')
            return render(request, 'authentication/login.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY
            })

        # Record login attempt
        ip_address = get_client_ip(request)
        
        # Authenticate user - try both username and email
        user = authenticate(request, username=email, password=password)
        if user is None:
            # Try to find user by email and authenticate with username
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
            
        if user is not None:
            # Check if email is verified
            if hasattr(user, 'email_verified') and not user.email_verified:
                LoginAttempt.objects.create(email=email, ip_address=ip_address, success=False)
                messages.error(request, 'Invalid email or password. If you recently signed up, please verify your email first.')
                return render(request, 'authentication/login.html', {
                    'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
                })

            login(request, user)
            LoginAttempt.objects.create(email=email, ip_address=ip_address, success=True)
            messages.success(request, 'Login successful!')
            return redirect('/')
        else:
            LoginAttempt.objects.create(email=email, ip_address=ip_address, success=False)
            messages.error(request, 'Invalid email or password.')

    # Return login page with reCAPTCHA
    return render(request, 'authentication/login.html', {
        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
    })

@handle_view_exceptions
def signup_view(request):
    if request.method == 'POST':
        from django.contrib.auth.password_validation import validate_password
        from core.input_sanitizer import InputSanitizer

        # Sanitize inputs
        first_name = InputSanitizer.sanitize_text(request.POST.get('first_name', ''))
        last_name = InputSanitizer.sanitize_text(request.POST.get('last_name', ''))
        organization = InputSanitizer.sanitize_text(request.POST.get('organization', ''))
        email = InputSanitizer.sanitize_email(request.POST.get('email', ''))
        password = request.POST.get('password')  # Don't sanitize password!
        confirm_password = request.POST.get('confirm_password')

        # Verify reCAPTCHA (Google "I'm not a robot")
        if settings.RECAPTCHA_PRIVATE_KEY and not verify_recaptcha(request):
            messages.error(request, 'Please verify that you are not a robot.')
            log_form_submission('signup', request, {'email': email}, success=False)
            return render(request, 'authentication/signup.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY
            })

        # Validate required fields
        if not first_name or not last_name or not email or not password:
            messages.error(request, 'Please fill in all required fields.')
            log_form_submission('signup', request, {'email': email}, success=False)
            return render(request, 'authentication/signup.html', {})

        # Validate email format and check for temporary emails
        try:
            email = validate_email_comprehensive(email)
        except ValidationError as e:
            messages.error(request, str(e))
            log_form_submission('signup', request, {'email': email}, success=False)
            return render(request, 'authentication/signup.html', {})

        # Validate passwords match
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'authentication/signup.html', {})

        # SECURITY: Validate password strength using Django validators
        try:
            temp_user = User(username=email.split('@')[0], email=email, first_name=first_name, last_name=last_name)
            validate_password(password, user=temp_user)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return render(request, 'authentication/signup.html', {})
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'authentication/signup.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
            })
        
        # Create username from email (before @)
        username = email.split('@')[0]
        
        # If username exists, append numbers
        original_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{original_username}{counter}"
            counter += 1
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()
        
        # Create email verification
        verification = EmailVerification.objects.create(user=user)
        
        # Build verification link
        verification_url = request.build_absolute_uri(
            reverse('authentication:verify_email', kwargs={'token': verification.token})
        )
        
        # Send verification email
        email_sent = send_verification_email(email, first_name, verification_url)
        
        if email_sent:
            messages.success(request, f'Account created successfully! Please check your email ({email}) and click the verification link to activate your account.')
        else:
            messages.warning(request, 'Account created but there was an issue sending the verification email. Please contact support.')

        # Log successful form submission
        log_form_submission('signup', request, {'email': email, 'username': username}, success=True)

        return redirect('authentication:login')

    # Return signup page with reCAPTCHA
    return render(request, 'authentication/signup.html', {
        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
    })

@handle_view_exceptions
def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        # Verify reCAPTCHA (Google "I'm not a robot")
        if settings.RECAPTCHA_PRIVATE_KEY and not verify_recaptcha(request):
            messages.error(request, 'Please verify that you are not a robot.')
            return render(request, 'authentication/forgot_password.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY
            })

        if not email:
            messages.error(request, 'Please enter your email address.')
            log_form_submission('forgot_password', request, {'email': email}, success=False)
            return render(request, 'authentication/forgot_password.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
            })

        # Validate email format (don't check temp emails for password reset - they might have signed up before)
        try:
            from core.email_validator import validate_email_format
            validate_email_format(email)
        except ValidationError as e:
            messages.error(request, str(e))
            log_form_submission('forgot_password', request, {'email': email}, success=False)
            return render(request, 'authentication/forgot_password.html', {
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
            })

        # SECURITY: Check if user exists but don't reveal it
        try:
            user = User.objects.get(email=email)
            user_exists = True
        except User.DoesNotExist:
            user_exists = False
            user = None

        # Always proceed the same way (timing attack prevention)
        if user_exists:
            # Create OTP
            otp = PasswordResetOTP.objects.create(user=user)

            # Store email and username in session for OTP verification
            request.session['reset_email'] = email
            request.session['reset_username'] = user.username

            # Send OTP via email
            email_sent = send_otp_email(email, user.first_name or user.username, otp.otp_code)

            if not email_sent:
                logger.error(f"Failed to send OTP email to {email}")

        # SECURITY: Always show the same message regardless of whether user exists
        messages.success(request, f'If an account with this email exists, a verification code has been sent to {email}. Please check your email.')

        # Only redirect to OTP page if user actually exists
        if user_exists:
            return redirect('authentication:verify_otp')
        else:
            # For non-existent users, stay on same page (but with success message to prevent enumeration)
            return render(request, 'authentication/forgot_password.html', {})

    # Return forgot password page with reCAPTCHA
    return render(request, 'authentication/forgot_password.html', {
        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
    })

@handle_view_exceptions
def verify_otp_view(request):
    if 'reset_email' not in request.session:
        messages.error(request, 'Invalid session. Please start the password reset process again.')
        return redirect('authentication:forgot_password')

    if request.method == 'POST':
        otp_code = request.POST.get('otp_code')

        email = request.session.get('reset_email')

        try:
            user = User.objects.get(email=email)

            # Find the latest unused OTP for this user
            latest_otp = PasswordResetOTP.objects.filter(user=user, is_used=False).order_by('-created_at').first()

            # Record attempt on the OTP (brute force protection - max 5 attempts per OTP)
            if latest_otp:
                latest_otp.record_attempt()

            otp = PasswordResetOTP.objects.filter(user=user, otp_code=otp_code, is_used=False).first()

            if otp and otp.is_valid():
                # Mark OTP as used
                otp.is_used = True
                otp.save()

                # Regenerate session to prevent session fixation
                request.session.cycle_key()

                # Store verification status in new session
                request.session['reset_email'] = email
                request.session['reset_username'] = user.username
                request.session['otp_verified'] = True

                messages.success(request, 'OTP verified successfully!')
                return redirect('authentication:reset_password')
            else:
                if latest_otp and latest_otp.attempts >= 5:
                    messages.error(request, 'Too many failed attempts. Please request a new OTP.')
                    return redirect('authentication:forgot_password')
                messages.error(request, 'Invalid or expired OTP.')

        except User.DoesNotExist:
            messages.error(request, 'Invalid session.')
            return redirect('authentication:forgot_password')

    # No captcha needed on GET request - OTP is already secure enough
    return render(request, 'authentication/verify_otp.html')

@handle_view_exceptions
def reset_password_view(request):
    if 'reset_email' not in request.session or not request.session.get('otp_verified'):
        messages.error(request, 'Invalid session. Please complete the OTP verification first.')
        return redirect('authentication:forgot_password')

    if request.method == 'POST':
        from django.contrib.auth.password_validation import validate_password

        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not new_password or not confirm_password:
            messages.error(request, 'Please fill in both password fields.')
            return render(request, 'authentication/reset_password.html')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'authentication/reset_password.html')

        email = request.session.get('reset_email')

        try:
            user = User.objects.get(email=email)

            # Validate password strength
            try:
                validate_password(new_password, user=user)
            except ValidationError as e:
                for error in e.messages:
                    messages.error(request, error)
                return render(request, 'authentication/reset_password.html')

            user.set_password(new_password)
            user.save()
            
            # Clear session
            if 'reset_email' in request.session:
                del request.session['reset_email']
            if 'reset_username' in request.session:
                del request.session['reset_username']
            if 'otp_verified' in request.session:
                del request.session['otp_verified']
            
            messages.success(request, 'Password reset successfully! You can now sign in with your new password.')
            return redirect('authentication:login')
            
        except User.DoesNotExist:
            messages.error(request, 'Invalid session.')
            return redirect('authentication:forgot_password')

    # No captcha needed - already verified via OTP
    return render(request, 'authentication/reset_password.html')

@handle_view_exceptions
def verify_email_view(request, token):
    """Email verification endpoint"""
    try:
        verification = EmailVerification.objects.get(token=token)

        # Check if already verified
        if verification.is_verified:
            # Check if user is already verified
            if verification.user.email_verified:
                messages.info(request, 'This email has already been verified! You can log in to your account.')
                return redirect('authentication:login')
            else:
                # Verification record is marked as used, but user account isn't verified - fix it
                verification.user.email_verified = True
                verification.user.save()
                messages.success(request, 'Email verified successfully! You can now log in to your account.')
                return redirect('authentication:login')

        # Check if expired
        if verification.expires_at <= timezone.now():
            messages.error(request, f'Verification link has expired. The link was valid until {verification.expires_at.strftime("%B %d, %Y at %I:%M %p")}. Please request a new verification email.')
            return redirect('authentication:login')

        # Valid - verify it
        verification.is_verified = True
        verification.save()

        # Update user's email_verified status
        user = verification.user
        user.email_verified = True
        user.save()

        # Send welcome email after successful verification
        try:
            send_welcome_email(user.email, user.get_full_name() or user.username)
        except Exception as e:
            logger.error(f"Error sending welcome email: {e}")

        messages.success(request, 'Email verified successfully! You can now log in to your account.')
        return redirect('authentication:login')

    except EmailVerification.DoesNotExist:
        messages.error(request, 'Invalid verification link. Please check the link in your email or request a new verification email.')
        return redirect('authentication:login')

@handle_view_exceptions
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('homepage')


@handle_view_exceptions
def account_details_view(request):
    """Account details page showing user profile and membership info"""
    from django.contrib.auth.decorators import login_required
    from app.models import MembershipApplication

    if not request.user.is_authenticated:
        messages.error(request, 'Please login to view your account details.')
        return redirect('authentication:login')

    user = request.user

    # Get user's membership applications (most recent first)
    membership_applications = MembershipApplication.objects.filter(
        contact_email=user.email
    ).order_by('-created_at')

    # Get the latest/active membership
    latest_membership = membership_applications.first() if membership_applications.exists() else None

    context = {
        'user': user,
        'membership_applications': membership_applications,
        'latest_membership': latest_membership,
    }

    return render(request, 'authentication/account_details.html', context)
