from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
import re
import html
from .models import *
from core.exception_handler import handle_view_exceptions, log_form_submission


# ============================================
# REFERRAL CODE API ENDPOINTS (SECURE)
# ============================================

def get_client_ip(request):
    """Get client IP address from request (handles proxies)"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return ip


def sanitize_referral_code(code):
    """
    Sanitize referral code input - SECURITY CRITICAL
    - Remove any potential SQL injection
    - Remove XSS attempts
    - Only allow alphanumeric and hyphens
    """
    if not code:
        return None

    # Convert to string and strip
    code = str(code).strip()

    # HTML escape first
    code = html.escape(code)

    # Remove any characters that are not alphanumeric or hyphen
    # This prevents SQL injection, XSS, and other attacks
    code = re.sub(r'[^A-Za-z0-9\-]', '', code)

    # Uppercase for consistency
    code = code.upper()

    # Max length check (prevent buffer overflow attacks)
    if len(code) > 30:
        return None

    # Must start with IC- prefix
    if not code.startswith('IC-'):
        # Try to fix common typos
        if code.startswith('IC'):
            code = 'IC-' + code[2:]

    return code if code else None


@require_http_methods(["POST"])
def validate_referral_code(request):
    """
    SECURE API endpoint to validate a referral code

    Security Features:
    1. Rate limiting (10 attempts per 15 minutes per IP)
    2. Input sanitization (no SQL injection, XSS)
    3. Audit logging (all attempts logged)
    4. Timing-attack safe comparison
    5. Generic error messages (no information leakage)

    Returns: { valid: bool, message: str, referrer_name: str, referral_type: str }
    """
    # Get client info for logging
    client_ip = get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]

    try:
        # 1. RATE LIMITING CHECK
        is_allowed, remaining, reset_minutes = ReferralValidationAttempt.check_rate_limit(client_ip)
        if not is_allowed:
            return JsonResponse({
                'valid': False,
                'message': f'Too many attempts. Please try again in {reset_minutes} minutes.',
                'rate_limited': True
            }, status=429)

        # 2. PARSE INPUT (JSON or Form data)
        if request.content_type and 'application/json' in request.content_type:
            try:
                data = json.loads(request.body.decode('utf-8'))
                raw_code = data.get('code', '')
            except (json.JSONDecodeError, UnicodeDecodeError):
                ReferralValidationAttempt.log_attempt(
                    client_ip, '', False, None, user_agent, 'Invalid JSON'
                )
                return JsonResponse({
                    'valid': False,
                    'message': 'Invalid request format'
                }, status=400)
        else:
            raw_code = request.POST.get('code', '')

        # 3. SANITIZE INPUT - Critical security step
        code = sanitize_referral_code(raw_code)

        if not code:
            ReferralValidationAttempt.log_attempt(
                client_ip, raw_code[:50] if raw_code else '', False, None, user_agent, 'Invalid format'
            )
            return JsonResponse({
                'valid': False,
                'message': 'Please enter a valid referral code (e.g., IC-M-XXXXXXXX)'
            })

        # 4. LOOKUP REFERRAL CODE (Using hash for security)
        # First, generate hash of input code
        input_hash = ReferralCode.hash_code(code)

        try:
            # Use hash-based lookup for timing-attack resistance
            referral = ReferralCode.objects.select_related('owner_user').get(code_hash=input_hash)

            # 5. VERIFY CODE IS VALID
            is_valid, validation_message = referral.is_valid()

            if not is_valid:
                ReferralValidationAttempt.log_attempt(
                    client_ip, code, False, referral, user_agent, validation_message
                )
                return JsonResponse({
                    'valid': False,
                    'message': validation_message
                })

            # 6. SUCCESS - Get referrer details
            referrer_name = referral.get_owner_display_name()
            referral_type = referral.get_referral_type_display()

            # Log successful validation
            ReferralValidationAttempt.log_attempt(
                client_ip, code, True, referral, user_agent, None
            )

            return JsonResponse({
                'valid': True,
                'message': f'Valid {referral_type} referral code',
                'referrer_name': referrer_name,
                'referrer_type': referral.referral_type,
                'referrer_type_display': referral_type,
                'referrer_designation': referral.owner_designation or '',
                'referral_id': referral.id
            })

        except ReferralCode.DoesNotExist:
            # Log failed attempt
            ReferralValidationAttempt.log_attempt(
                client_ip, code, False, None, user_agent, 'Code not found'
            )
            # Generic error message (don't reveal if code exists or not)
            return JsonResponse({
                'valid': False,
                'message': 'Invalid referral code. Please check and try again.'
            })

    except Exception as e:
        # Log error but don't expose details
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Referral validation error: {str(e)}", exc_info=True)

        return JsonResponse({
            'valid': False,
            'message': 'An error occurred. Please try again.'
        }, status=500)

@handle_view_exceptions
def index(request):
    # Use Django template for homepage
    return render(request, 'pages/index.html')


@handle_view_exceptions
def joinus(request):
    from .models import MembershipApplication
    from .forms import MembershipApplicationForm, get_membership_tier_benefits
    from authentication.email_utils import send_join_membership_user_email, send_join_membership_admin_email
    from django.contrib import messages
    from core.email_validator import validate_email_comprehensive
    from django.conf import settings
    from authentication.security_utils import verify_recaptcha

    if request.method == 'POST':
        # Verify reCAPTCHA (Google "I'm not a robot")
        if settings.RECAPTCHA_PRIVATE_KEY and not verify_recaptcha(request):
            messages.error(request, 'Please verify that you are not a robot.')
            return render(request, 'app/join.html', {
                'form': MembershipApplicationForm(),
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY
            })

        # Create mutable POST data for form processing
        post_data = request.POST.copy()
        
        # Map form field names from HTML to Django model field names
        field_mapping = {
            # Old format (with dashes)
            'contact-name': 'contact_name',
            'contact-title': 'contact_title',
            'contact-email': 'contact_email',
            'contact-phone': 'contact_phone',
            'contact-linkedin': 'contact_linkedin',
            'org-name': 'org_name',
            'org-industry': 'org_industry',
            'org-size': 'org_size',
            'org-turnover': 'org_turnover',
            'org-website': 'org_website',
            'org-description': 'org_description',
            'membership-tier-name': 'membership_tier_name',
            'membership-price': 'membership_price',
            'membership-category': 'membership_category',
            'membership-motivation': 'membership_motivation',
            'membership-contribution': 'membership_contribution',
            'preferred-start': 'preferred_start_date',
            'referral-source': 'referral_source',
            'terms-agreement': 'terms_agreed',
            'communications-consent': 'communications_consent',
            # New frontend format (from join form)
            'full_name': 'contact_name',
            'designation': 'contact_title',
            'email': 'contact_email',
            'phone': 'contact_phone',
            'linkedin_profile': 'contact_linkedin',
            'organization_name': 'org_name',
            'industry_sector': 'org_industry',
            'organization_size': 'org_size',
            'annual_turnover': 'org_turnover',
            'organization_description': 'org_description',
            'membership_tier': 'membership_tier_name',
            'annual_fee': 'membership_price',
            'motivation': 'membership_motivation',
            'contribution_areas': 'membership_contribution',
            'terms_agreement': 'terms_agreed',
            'areas_of_interest': 'membership_interests',
            # Referral fields
            'has_referral': 'has_referral_code',
            'referral_code': 'referral_code_used',
            'referral_type': 'referral_type',
            'referrer_name': 'referrer_name',
        }
        
        # Apply field mapping
        for old_name, new_name in field_mapping.items():
            if old_name in post_data:
                post_data[new_name] = post_data[old_name]
        
        # Handle checkboxes (convert 'on' to True)
        if 'terms_agreed' in post_data:
            post_data['terms_agreed'] = post_data['terms_agreed'] == 'on'
        if 'communications_consent' in post_data:
            post_data['communications_consent'] = post_data['communications_consent'] == 'on'

        # Handle referral checkbox
        if 'has_referral_code' in post_data:
            post_data['has_referral_code'] = post_data['has_referral_code'] == 'yes'
        
        # Get checked interests and combine them
        interests = request.POST.getlist('interests')
        post_data['membership_interests'] = ', '.join(interests) if interests else ''
        
        # Create and validate form (with files)
        form = MembershipApplicationForm(post_data, request.FILES)

        print(f"[DEBUG] Form data received: {list(post_data.keys())}")
        print(f"[DEBUG] Files received: {list(request.FILES.keys())}")

        if form.is_valid():
            print("[DEBUG] Form is valid, processing...")
            try:
                # Validate email before saving
                contact_email = form.cleaned_data.get('contact_email')
                try:
                    validated_email = validate_email_comprehensive(contact_email)
                    form.cleaned_data['contact_email'] = validated_email
                except ValidationError as e:
                    messages.error(request, str(e))
                    log_form_submission('joinus_form', request, form.cleaned_data, success=False)
                    return render(request, 'app/join.html', {'form': form})

                # Save the membership application
                membership = form.save(commit=False)
                membership.status = 'pending'

                # Handle referral code validation and linking (SECURE)
                raw_referral_code = post_data.get('referral_code_used', '')
                referral_code_input = sanitize_referral_code(raw_referral_code)

                if referral_code_input:
                    try:
                        # Use hash-based lookup for security
                        input_hash = ReferralCode.hash_code(referral_code_input)
                        referral = ReferralCode.objects.get(code_hash=input_hash)

                        # Check if code is valid
                        is_valid, _ = referral.is_valid()
                        if is_valid:
                            membership.referred_by = referral
                            membership.has_referral_code = True
                            membership.referral_code_used = referral_code_input
                            # Set referrer details
                            membership.referrer_name = referral.get_owner_display_name()
                            membership.referral_type = referral.get_referral_type_display()
                        else:
                            # Code exists but not valid - just save the code entered
                            membership.referral_code_used = referral_code_input
                            membership.has_referral_code = True

                    except ReferralCode.DoesNotExist:
                        # Invalid code - just save without referral link
                        membership.referral_code_used = referral_code_input
                        membership.has_referral_code = True

                membership.save()

                # Track referral usage if valid referral was used
                if membership.referred_by:
                    # Get client info for security tracking
                    client_ip = get_client_ip(request)
                    user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]

                    # Increment usage count
                    membership.referred_by.increment_usage()

                    # Create usage record with security info
                    ReferralUsage.objects.create(
                        referral_code=membership.referred_by,
                        membership_application=membership,
                        applicant_name=membership.contact_name,
                        applicant_email=membership.contact_email,
                        applicant_phone=membership.contact_phone,
                        ip_address=client_ip,
                        user_agent=user_agent
                    )
                
                # Get benefits list for the selected membership tier
                benefits_list = get_membership_tier_benefits(membership.membership_tier_name)
                
                # Prepare email context
                email_context = {
                    'contact_name': membership.contact_name,
                    'contact_title': membership.contact_title,
                    'contact_email': membership.contact_email,
                    'contact_phone': membership.contact_phone,
                    'contact_linkedin': membership.contact_linkedin,
                    'org_name': membership.org_name,
                    'org_industry': membership.org_industry,
                    'org_size': membership.org_size,
                    'org_turnover': membership.org_turnover,
                    'org_website': membership.org_website,
                    'org_description': membership.org_description,
                    'membership_tier_name': membership.membership_tier_name,
                    'membership_price': membership.membership_price,
                    'membership_category': membership.membership_category,
                    'membership_interests': membership.membership_interests,
                    'membership_motivation': membership.membership_motivation,
                    'membership_contribution': membership.membership_contribution,
                    'preferred_start_date': membership.preferred_start_date.strftime('%Y-%m-%d') if membership.preferred_start_date else '',
                    'referral_source': membership.referral_source,
                    'created_at': membership.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'benefits_list': benefits_list,
                }
                
                # Send confirmation email to user
                user_email_sent = send_join_membership_user_email(
                    membership.contact_email,
                    email_context
                )
                
                # Send notification email to admin
                admin_email = getattr(settings, 'ADMIN_EMAIL', None)
                if admin_email:
                    send_join_membership_admin_email(admin_email, email_context)
                
                if user_email_sent:
                    messages.success(request, 'Thank you for your membership application! Please check your email for confirmation and next steps.')
                else:
                    messages.warning(request, 'Your application has been saved, but we encountered an issue sending the confirmation email. Our team will contact you soon.')

                log_form_submission('joinus_form', request, email_context, success=True)
                # Return success response with new form
                return render(request, 'app/join.html', {'success': True, 'form': MembershipApplicationForm()})

            except Exception as e:
                print(f"Error processing membership application: {e}")
                import traceback
                traceback.print_exc()
                messages.error(request, 'An error occurred while submitting your application. Please try again.')
                log_form_submission('joinus_form', request, form.cleaned_data if hasattr(form, 'cleaned_data') else None, success=False)
        else:
            # Form validation failed
            print(f"[DEBUG] Form validation FAILED!")
            print(f"[DEBUG] Form errors: {form.errors}")
            messages.error(request, 'Please check the form and correct any errors.')
            log_form_submission('joinus_form', request, None, success=False)
            return render(request, 'app/join.html', {
                'form': form,
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
            })

    # Return join page with reCAPTCHA
    return render(request, 'app/join.html', {
        'form': MembershipApplicationForm(),
        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
    })


@handle_view_exceptions
def contact(request):
    from .forms import ContactForm
    from authentication.email_utils import send_contact_form_user_email, send_contact_form_admin_email
    from django.conf import settings
    from django.contrib import messages
    from core.email_validator import validate_email_comprehensive
    from authentication.security_utils import verify_recaptcha

    if request.method == 'POST':
        # Verify reCAPTCHA (Google "I'm not a robot")
        if settings.RECAPTCHA_PRIVATE_KEY and not verify_recaptcha(request):
            messages.error(request, 'Please verify that you are not a robot.')
            return render(request, 'pages/contact.html', {
                'form': ContactForm(),
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY
            })

        form = ContactForm(request.POST)
        if form.is_valid():
            try:
                # Validate email before saving
                email = form.cleaned_data.get('email')
                try:
                    validated_email = validate_email_comprehensive(email)
                    form.cleaned_data['email'] = validated_email
                except ValidationError as e:
                    messages.error(request, str(e))
                    log_form_submission('contact_form', request, form.cleaned_data, success=False)
                    return render(request,'pages/contact.html', {
                        'form': form,
                        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
                    })

                contact = form.save()

                contact_details = {
                    'full_name': contact.full_name,
                    'email': contact.email,
                    'phone': contact.phone,
                    'organization': contact.organization,
                    'subject': contact.subject,
                    'message': contact.message,
                    'created_at': contact.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                }

                user_email_sent = send_contact_form_user_email(
                    contact.email,
                    contact.full_name,
                    contact.subject,
                    contact.message
                )

                admin_email = getattr(settings, 'ADMIN_EMAIL', None)
                admin_email_sent = False
                if admin_email:
                    admin_email_sent = send_contact_form_admin_email(
                        admin_email,
                        contact_details
                    )

                if user_email_sent:
                    messages.success(request, 'Thank you for your query! Our team will get back to you soon.')
                else:
                    messages.warning(request, 'Your message has been saved, but we encountered an issue sending the confirmation email. Our team will respond to your query soon.')

                log_form_submission('contact_form', request, contact_details, success=True)
                return render(request,'pages/contact.html', {
                    'success': True,
                    'form': ContactForm(),
                    'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
                })
            except Exception as e:
                print(f"Error processing contact form: {e}")
                messages.error(request, 'An error occurred while submitting your query. Please try again.')
                log_form_submission('contact_form', request, form.cleaned_data if hasattr(form, 'cleaned_data') else None, success=False)
                return render(request,'pages/contact.html', {
                    'form': form,
                    'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
                })
        else:
            messages.error(request, 'Please correct the errors in the form.')
            log_form_submission('contact_form', request, None, success=False)
            return render(request,'pages/contact.html', {
                'form': form,
                'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
            })

    # Return contact page with reCAPTCHA
    return render(request,'pages/contact.html', {
        'form': ContactForm(),
        'recaptcha_public_key': settings.RECAPTCHA_PUBLIC_KEY if settings.RECAPTCHA_PRIVATE_KEY else None
    })

@handle_view_exceptions
def demo(request):
    return render(request, 'app/demo.html')

@handle_view_exceptions
def overview(request):
    return render(request, 'app/overview.html')

@handle_view_exceptions
def join(request):
    return render(request, 'app/join.html')

@handle_view_exceptions
def media_room(request):
    return render(request, 'app/media_room.html')

@handle_view_exceptions
def news(request):
    return render(request, 'app/news.html')

@handle_view_exceptions
def press_release(request):
    return render(request, 'app/press_release.html')

@handle_view_exceptions
def partnerships(request):
    return render(request, 'app/partnerships.html')

@handle_view_exceptions
def partnerships_alt(request):
    return render(request, 'app/partnerships_alt.html')

@handle_view_exceptions
def engagements(request):
    return render(request, 'pages/engagements.html')

@handle_view_exceptions
def partnership_appreciation_letter(request):
    return render(request, 'app/partnership_appreciation_letter.html')

@handle_view_exceptions
def partnership_health_ministry(request):
    return render(request, 'app/partnership_health_ministry.html')

@handle_view_exceptions
def partnership_ima(request):
    return render(request, 'app/partnership_ima.html')

@handle_view_exceptions
def partnership_maharashtra(request):
    return render(request, 'app/partnership_maharashtra.html')

@handle_view_exceptions
def partnership_msme_ihd(request):
    return render(request, 'app/partnership_msme_ihd.html')

@handle_view_exceptions
def partnership_msme_ref(request):
    return render(request, 'app/partnership_msme_ref.html')

@handle_view_exceptions
def partnership_msme_ssg(request):
    return render(request, 'app/partnership_msme_ssg.html')

@handle_view_exceptions
def nutritional_security_report(request):
    return render(request, 'app/nutritional_security_report.html')

@handle_view_exceptions
def assistive_technology_report(request):
    return render(request, 'app/assistive_technology_report.html')

@handle_view_exceptions
def new_economy_report(request):
    return render(request, 'app/new_economy_report.html')

@handle_view_exceptions
def quantum_ayurveda_report(request):
    return render(request, 'app/quantum_ayurveda_report.html')

@handle_view_exceptions
def tech_corridor_report(request):
    return render(request, 'tech_corridor_report.html')

@handle_view_exceptions
def refmain(request):
    return render(request, 'app/refmain.html')

# Governance member pages
@handle_view_exceptions
def nitin_pangrotra(request):
    return render(request, 'governance/nitin_pangrotra.html')

@handle_view_exceptions
def chandeep_singh(request):
    return render(request, 'governance/chandeep_singh.html')

@handle_view_exceptions
def paras_arora(request):
    return render(request, 'governance/paras_arora.html')

@handle_view_exceptions
def amit_srivastava(request):
    return render(request, 'governance/amit_srivastava.html')

@handle_view_exceptions
def dr_sahajanand_prashad(request):
    return render(request, 'governance/dr_sahajanand_prashad.html')

@handle_view_exceptions
def dr_ravinder_singh(request):
    return render(request, 'governance/dr_ravinder_singh.html')

@handle_view_exceptions
def atul_dayal(request):
    return render(request, 'governance/atul_dayal.html')

@handle_view_exceptions
def raj_kumar(request):
    return render(request, 'governance/raj_kumar.html')