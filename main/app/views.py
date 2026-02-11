from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core import signing
import json
import re
import html
import logging
from .models import *
from core.exception_handler import handle_view_exceptions, log_form_submission

logger = logging.getLogger(__name__)


# ============================================
# REFERRAL CODE API ENDPOINTS (SECURE)
# ============================================

def get_client_ip(request):
    """Get client IP address from request (handles proxies)"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR') or '0.0.0.0'
    return ip if ip else '0.0.0.0'


def sanitize_referral_code(code):
    """
    Sanitize referral code input - SECURITY CRITICAL
    - Remove any potential SQL injection
    - Remove XSS attempts
    - Only allow alphanumeric and hyphens
    - Validate prefix matches known types (IC-PD, IC-CT, IC-PT, IC-GV)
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

    # Validate it matches known prefix pattern: IC-PD-, IC-CT-, IC-PT-, IC-GV-
    # Also accept legacy prefixes IC-M-, IC-P-, IC-G- for backward compatibility
    valid_prefixes = ('IC-PD-', 'IC-CT-', 'IC-PT-', 'IC-GV-', 'IC-M-', 'IC-P-', 'IC-G-')
    if code and not any(code.startswith(p) for p in valid_prefixes):
        return None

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
                'message': 'Please enter a valid referral code (e.g., IC-CT-XXXXXXXX)'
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

            # 6. SUCCESS - Return minimal info (no IDs, no sensitive details)
            referral_type_display = referral.get_referral_type_display()

            # Log successful validation
            ReferralValidationAttempt.log_attempt(
                client_ip, code, True, referral, user_agent, None
            )

            # Only return what the frontend needs — NO database IDs, NO owner details
            return JsonResponse({
                'valid': True,
                'message': f'Valid {referral_type_display} referral code',
                'referrer_type_display': referral_type_display,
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
            # Scope fields
            'membership_scope': 'membership_scope',
            'privacy_policy': 'privacy_policy_accepted',
        }
        
        # Apply field mapping
        for old_name, new_name in field_mapping.items():
            if old_name in post_data:
                post_data[new_name] = post_data[old_name]
        
        # Handle checkboxes (convert 'on' to True)
        if 'terms_agreed' in post_data:
            post_data['terms_agreed'] = post_data['terms_agreed'] in ('on', 'true', 'True', True)
        if 'communications_consent' in post_data:
            post_data['communications_consent'] = post_data['communications_consent'] in ('on', 'true', 'True', True)
        if 'privacy_policy_accepted' in post_data:
            post_data['privacy_policy_accepted'] = post_data['privacy_policy_accepted'] in ('on', 'true', 'True', True)

        # Handle referral checkbox
        if 'has_referral_code' in post_data:
            post_data['has_referral_code'] = post_data['has_referral_code'] == 'yes'
        
        # Get checked interests and combine them
        interests = request.POST.getlist('interests')
        post_data['membership_interests'] = ', '.join(interests) if interests else ''
        
        # Create and validate form (with files)
        form = MembershipApplicationForm(post_data, request.FILES)

        if form.is_valid():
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

                # SECURITY: Force status to pending — prevent injection via Burp Suite
                membership.status = 'pending'
                # SECURITY: Ensure reviewed_by/reviewed_at are never set from POST
                membership.reviewed_by = None
                membership.reviewed_at = None
                membership.admin_notes = None

                # SECURITY: Re-validate scope server-side
                if membership.membership_scope not in ('national', 'international'):
                    membership.membership_scope = 'national'

                # Handle referral code validation and linking (SECURE)
                # SECURITY: referral_type and referrer_name are ALWAYS set server-side
                # from the verified referral code object. NEVER trust POST data for these.
                raw_referral_code = post_data.get('referral_code_used', '')
                referral_code_input = sanitize_referral_code(raw_referral_code)

                # Reset POST-supplied referral details (prevent Burp Suite tampering)
                membership.referral_type = None
                membership.referrer_name = None
                membership.has_referral_code = False
                membership.referral_code_used = None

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
                            # SECURITY: Set referrer details from verified DB object only
                            membership.referrer_name = referral.get_owner_display_name()
                            membership.referral_type = referral.get_referral_type_display()
                        else:
                            # Code exists but not valid — save the code but NO referral link
                            membership.referral_code_used = referral_code_input
                            membership.has_referral_code = True

                    except ReferralCode.DoesNotExist:
                        # Invalid code — save without referral link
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
                
                # Send emails via MS Graph API
                from core.graph_email import send_email_via_graph
                member_sender = getattr(settings, 'MS_MEMBER_EMAIL', '') or getattr(settings, 'MS_SYSTEM_EMAIL', '')

                # Thank you email to user
                user_email_sent = False
                if member_sender:
                    tier = email_context.get('membership_tier_name', 'Membership')
                    user_html = f"""
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <div style="background: #1e293b; padding: 30px; text-align: center; border-radius: 12px 12px 0 0;">
                            <h1 style="color: white; margin: 0; font-size: 24px;">Welcome to India Chamber!</h1>
                            <p style="color: #94a3b8; margin: 8px 0 0;">Membership Application Received</p>
                        </div>
                        <div style="padding: 30px; background: #f8fafc; border: 1px solid #e2e8f0;">
                            <p style="color: #1e293b; font-size: 16px;">Dear {email_context.get('contact_name', '')},</p>
                            <p style="color: #475569; line-height: 1.6;">Thank you for applying to join India Chamber of Business and Commerce. We have received your <strong>{tier}</strong> membership application.</p>
                            <div style="background: white; padding: 20px; border-radius: 8px; border-left: 4px solid #2563eb; margin: 20px 0;">
                                <p style="margin: 0 0 8px; color: #64748b; font-size: 13px;"><strong>Organization:</strong> {email_context.get('org_name', '')}</p>
                                <p style="margin: 0 0 8px; color: #64748b; font-size: 13px;"><strong>Tier:</strong> {tier}</p>
                                <p style="margin: 0; color: #64748b; font-size: 13px;"><strong>Category:</strong> {email_context.get('membership_category', '')}</p>
                            </div>
                            {'<div style="background: #f0fdf4; padding: 12px; border-radius: 8px; border-left: 4px solid #059669; margin: 15px 0;"><p style="margin: 0; color: #166534; font-size: 13px;"><strong>Referral Code:</strong> ' + str(membership.referral_code_used) + ' (Referred by: ' + str(membership.referrer_name or 'N/A') + ')</p></div>' if membership.has_referral_code and membership.referral_code_used else ''}
                            <p style="color: #475569; font-size: 14px;">Our team will review your application and get back to you within 3-5 business days.</p>
                        </div>
                        <div style="padding: 20px; text-align: center; background: #1e293b; border-radius: 0 0 12px 12px;">
                            <p style="color: #94a3b8; font-size: 12px; margin: 0;">India Chamber of Businesses and Commerce</p>
                        </div>
                    </div>
                    """
                    try:
                        user_email_sent = send_email_via_graph(
                            member_sender, membership.contact_email,
                            "Welcome to India Chamber - Membership Application Received", user_html
                        )
                    except Exception as e:
                        logger.error(f"Membership user email failed: {e}")

                # Notification email to member@ichamber.org (with document attachments)
                if member_sender:
                    # Build referral info section for admin email
                    referral_html = ''
                    if membership.has_referral_code and membership.referral_code_used:
                        referral_badge_color = '#dc2626' if membership.referred_by else '#f59e0b'
                        referral_status = 'VERIFIED' if membership.referred_by else 'UNVERIFIED'
                        referral_html = f"""
                                <tr><td colspan="2" style="padding: 12px 8px 4px; color: #059669; font-weight: 700; font-size: 14px; border-bottom: 2px solid #059669;">REFERRAL INFORMATION</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Referral Code</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;"><strong style="background: #f0fdf4; padding: 2px 8px; border-radius: 4px; color: #059669;">{membership.referral_code_used}</strong></td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Referrer Name</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{membership.referrer_name or 'N/A'}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Referrer Type</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{membership.referral_type or 'N/A'}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Status</td><td style="padding: 8px; border-bottom: 1px solid #f1f5f9;"><span style="background: {'#dcfce7' if membership.referred_by else '#fef3c7'}; color: {'#166534' if membership.referred_by else '#92400e'}; padding: 2px 8px; border-radius: 4px; font-weight: 600; font-size: 12px;">{referral_status} - APPLICATION CANNOT BE REJECTED</span></td></tr>
                        """

                    scope_label = 'International' if membership.membership_scope == 'international' else 'National'

                    admin_html = f"""
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <div style="background: #059669; padding: 20px; text-align: center; border-radius: 12px 12px 0 0;">
                            <h1 style="color: white; margin: 0; font-size: 20px;">New Membership Application</h1>
                            <p style="color: #d1fae5; margin: 5px 0 0; font-size: 13px;">{scope_label} Membership</p>
                        </div>
                        <div style="padding: 25px; background: #fff; border: 1px solid #e2e8f0;">
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Name</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('contact_name', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Title</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('contact_title', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Email</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('contact_email', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Phone</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('contact_phone', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Organization</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('org_name', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Industry</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('org_industry', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Scope</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;"><strong>{scope_label}</strong></td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Tier</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('membership_tier_name', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Category</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('membership_category', '')}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Price</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{email_context.get('membership_price', '')}</td></tr>
                                {referral_html}
                            </table>
                            <p style="color: #94a3b8; font-size: 12px; margin: 15px 0 0;">Submitted: {email_context.get('created_at', '')}</p>
                            {'<p style="color: #64748b; font-size: 12px; margin: 5px 0 0;"><strong>Documents attached below.</strong></p>' if membership.membership_scope == 'national' else '<p style="color: #64748b; font-size: 12px; margin: 5px 0 0;">International member - Privacy policy accepted, no documents required.</p>'}
                        </div>
                    </div>
                    """

                    # Prepare document attachments for admin email
                    email_attachments = []
                    doc_fields = [
                        ('balance_sheet', 'Balance_Sheet'),
                        ('incorporation_certificate', 'Incorporation_Certificate'),
                        ('tax_certificate', 'Tax_Certificate'),
                    ]
                    for field_name, display_name in doc_fields:
                        doc_file = getattr(membership, field_name, None)
                        if doc_file and doc_file.name:
                            try:
                                doc_file.open('rb')
                                file_bytes = doc_file.read()
                                doc_file.close()
                                file_ext = doc_file.name.split('.')[-1].lower()
                                content_type = 'application/pdf' if file_ext == 'pdf' else 'application/octet-stream'
                                email_attachments.append({
                                    'name': f"{display_name}_{membership.contact_name.replace(' ', '_')}.{file_ext}",
                                    'content_bytes': file_bytes,
                                    'content_type': content_type,
                                })
                            except Exception as doc_err:
                                logger.error(f"Failed to attach {field_name}: {doc_err}")

                    try:
                        send_email_via_graph(
                            member_sender, member_sender,
                            f"New Membership: {email_context.get('membership_tier_name', '')} - {email_context.get('contact_name', '')}",
                            admin_html,
                            attachments=email_attachments if email_attachments else None
                        )
                    except Exception as e:
                        logger.error(f"Membership admin email failed: {e}")
                
                if user_email_sent:
                    messages.success(request, 'Thank you for your membership application! Please check your email for confirmation and next steps.')
                else:
                    messages.warning(request, 'Your application has been saved, but we encountered an issue sending the confirmation email. Our team will contact you soon.')

                log_form_submission('joinus_form', request, email_context, success=True)
                # Return success response with new form
                return render(request, 'app/join.html', {'success': True, 'form': MembershipApplicationForm()})

            except Exception as e:
                logger.error(f"Membership application error: {e}", exc_info=True)
                messages.error(request, 'An error occurred while submitting your application. Please try again.')
                log_form_submission('joinus_form', request, form.cleaned_data if hasattr(form, 'cleaned_data') else None, success=False)
        else:
            # Form validation failed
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

                # Send emails via MS Graph API
                from core.graph_email import send_email_via_graph
                contact_sender = getattr(settings, 'MS_CONTACT_EMAIL', '') or getattr(settings, 'MS_SYSTEM_EMAIL', '')

                # Thank you email to user
                user_email_sent = False
                if contact_sender:
                    thank_you_html = f"""
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <div style="background: #1e293b; padding: 30px; text-align: center; border-radius: 12px 12px 0 0;">
                            <h1 style="color: white; margin: 0; font-size: 24px;">Thank You for Contacting Us</h1>
                            <p style="color: #94a3b8; margin: 8px 0 0;">India Chamber of Business and Commerce</p>
                        </div>
                        <div style="padding: 30px; background: #f8fafc; border: 1px solid #e2e8f0;">
                            <p style="color: #1e293b; font-size: 16px;">Dear {contact.full_name},</p>
                            <p style="color: #475569; line-height: 1.6;">Thank you for reaching out to India Chamber. We have received your query and our team will get back to you shortly.</p>
                            <div style="background: white; padding: 20px; border-radius: 8px; border-left: 4px solid #2563eb; margin: 20px 0;">
                                <p style="margin: 0 0 8px; color: #64748b; font-size: 13px;"><strong>Subject:</strong> {contact.subject}</p>
                                <p style="margin: 0; color: #64748b; font-size: 13px;"><strong>Message:</strong> {contact.message}</p>
                            </div>
                            <p style="color: #475569; font-size: 14px;">We typically respond within 24-48 hours.</p>
                        </div>
                        <div style="padding: 20px; text-align: center; background: #1e293b; border-radius: 0 0 12px 12px;">
                            <p style="color: #94a3b8; font-size: 12px; margin: 0;">India Chamber of Business and Commerce</p>
                        </div>
                    </div>
                    """
                    try:
                        user_email_sent = send_email_via_graph(
                            contact_sender, contact.email,
                            "Thank You for Contacting India Chamber", thank_you_html
                        )
                    except Exception as e:
                        logger.error(f"User thank you email failed: {e}")

                # Notification email to contact@ichamber.org
                admin_email_sent = False
                if contact_sender:
                    admin_html = f"""
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <div style="background: #dc2626; padding: 20px; text-align: center; border-radius: 12px 12px 0 0;">
                            <h1 style="color: white; margin: 0; font-size: 20px;">New Contact Query Received</h1>
                        </div>
                        <div style="padding: 25px; background: #fff; border: 1px solid #e2e8f0;">
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Name</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{contact.full_name}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Email</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{contact.email}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Phone</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{contact.phone}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Organization</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{contact.organization}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600; border-bottom: 1px solid #f1f5f9;">Subject</td><td style="padding: 8px; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{contact.subject}</td></tr>
                                <tr><td style="padding: 8px; color: #64748b; font-weight: 600;" colspan="2"><strong>Message:</strong></td></tr>
                                <tr><td style="padding: 8px 8px 20px; color: #1e293b;" colspan="2">{contact.message}</td></tr>
                            </table>
                            <p style="color: #94a3b8; font-size: 12px; margin: 15px 0 0;">Submitted: {contact_details['created_at']}</p>
                        </div>
                    </div>
                    """
                    try:
                        admin_email_sent = send_email_via_graph(
                            contact_sender, contact_sender,
                            f"New Contact Query: {contact.subject} - from {contact.full_name}",
                            admin_html
                        )
                    except Exception as e:
                        logger.error(f"Admin notification email failed: {e}")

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
                logger.error(f"Error processing contact form: {e}")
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