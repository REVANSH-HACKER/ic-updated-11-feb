"""
Email utilities - All emails sent via Microsoft Graph API using contact@ichamber.org
"""
from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

SENDER = None  # resolved lazily


def _get_sender():
    global SENDER
    if SENDER is None:
        SENDER = getattr(settings, 'MS_CONTACT_EMAIL', '') or getattr(settings, 'MS_SYSTEM_EMAIL', '') or 'contact@ichamber.org'
    return SENDER


def send_html_email(subject, template_name, context, recipient_list):
    """Send HTML email via MS Graph API using Django template"""
    from core.graph_email import send_email_via_graph
    try:
        html_content = render_to_string(template_name, context)
        sender = _get_sender()
        result = send_email_via_graph(sender, recipient_list, subject, html_content)
        if result:
            print(f"[EMAIL] Sent: {subject} -> {recipient_list}")
        else:
            print(f"[EMAIL] Failed: {subject} -> {recipient_list}")
        return result
    except Exception as e:
        print(f"[EMAIL] Error sending email: {e}")
        logger.error(f"Error sending email to {recipient_list}: {e}", exc_info=True)
        return False


def send_verification_email(recipient_email, username, verification_link):
    """Send verification email using template"""
    context = {
        'username': username,
        'verification_link': verification_link,
    }
    return send_html_email(
        subject="Welcome to India Chamber - Please Verify Your Email",
        template_name='emails/verification_email.html',
        context=context,
        recipient_list=[recipient_email]
    )


def send_welcome_email(recipient_email, username):
    """Send welcome email after successful verification"""
    context = {
        'username': username,
        'admin_email': getattr(settings, 'ADMIN_EMAIL', 'contact@ichamber.org'),
    }
    return send_html_email(
        subject="Welcome to India Chamber - Let's Get Started!",
        template_name='emails/welcome_email.html',
        context=context,
        recipient_list=[recipient_email]
    )


def send_otp_email(recipient_email, username, otp_code):
    """Send OTP email for password reset"""
    context = {
        'username': username,
        'otp_code': otp_code,
        'admin_email': getattr(settings, 'ADMIN_EMAIL', 'contact@ichamber.org'),
    }
    return send_html_email(
        subject="Password Reset Verification Code - India Chamber",
        template_name='emails/otp_email.html',
        context=context,
        recipient_list=[recipient_email]
    )


def send_contact_form_user_email(recipient_email, user_name, subject_text='', message_text=''):
    """Send thank you email to user for contact form submission"""
    context = {
        'user_name': user_name,
        'subject': subject_text,
        'message': message_text,
        'admin_email': getattr(settings, 'ADMIN_EMAIL', 'contact@ichamber.org'),
    }
    return send_html_email(
        subject="Thank You for Contacting India Chamber",
        template_name='emails/contact_form_user.html',
        context=context,
        recipient_list=[recipient_email]
    )


def send_contact_form_admin_email(admin_email, contact_details):
    """Send notification email to admin for contact form submission"""
    context = {
        'full_name': contact_details.get('full_name', ''),
        'email': contact_details.get('email', ''),
        'phone': contact_details.get('phone', ''),
        'organization': contact_details.get('organization', ''),
        'subject': contact_details.get('subject', ''),
        'message': contact_details.get('message', ''),
        'created_at': contact_details.get('created_at', ''),
    }
    return send_html_email(
        subject=f"New Contact Form: {contact_details.get('subject', 'No Subject')}",
        template_name='emails/contact_form_admin.html',
        context=context,
        recipient_list=[admin_email]
    )


def send_ref_registration_user_email(recipient_email, user_name, registration_details):
    """Send thank you email to user for REF 2026 registration with brochure attachment"""
    import os
    from core.graph_email import send_email_via_graph

    context = {
        'user_name': user_name,
        'full_name': registration_details.get('full_name', ''),
        'email': registration_details.get('email', ''),
        'phone': registration_details.get('phone', ''),
        'organization': registration_details.get('organization', ''),
        'position': registration_details.get('position', ''),
        'country': registration_details.get('country', ''),
        'area_of_interest': registration_details.get('area_of_interest', ''),
        'dietary_requirements': registration_details.get('dietary_requirements', 'None specified'),
        'accommodation_needed': 'Yes' if registration_details.get('accommodation_needed') else 'No',
        'payment_mode': registration_details.get('payment_mode', ''),
        'admin_email': getattr(settings, 'ADMIN_EMAIL', 'contact@ichamber.org'),
    }

    try:
        html_content = render_to_string('emails/ref_registration_user.html', context)
        sender = _get_sender()

        # Try to attach brochure PDF
        attachments = []
        brochure_path = os.path.join(settings.BASE_DIR, 'static', 'documents', 'REF_2026_Brochure.pdf')
        if os.path.exists(brochure_path):
            with open(brochure_path, 'rb') as pdf_file:
                attachments.append({
                    'name': 'REF_2026_Brochure.pdf',
                    'content_bytes': pdf_file.read(),
                    'content_type': 'application/pdf',
                })
            print(f"[EMAIL] Attached REF 2026 brochure")

        result = send_email_via_graph(
            sender, recipient_email,
            "Welcome to REF 2026 - Registration Confirmed!",
            html_content,
            attachments=attachments if attachments else None
        )
        print(f"[EMAIL] REF registration email {'sent' if result else 'FAILED'}: {recipient_email}")
        return result

    except Exception as e:
        print(f"[EMAIL] Error sending REF registration email: {e}")
        logger.error(f"Error sending REF registration email: {e}", exc_info=True)
        return False


def send_ref_registration_admin_email(admin_email, registration_details):
    """Send admin notification email for new REF 2026 registration"""
    context = {
        'full_name': registration_details.get('full_name', ''),
        'email': registration_details.get('email', ''),
        'phone': registration_details.get('phone', ''),
        'organization': registration_details.get('organization', ''),
        'position': registration_details.get('position', ''),
        'country': registration_details.get('country', ''),
        'area_of_interest': registration_details.get('area_of_interest', ''),
        'dietary_requirements': registration_details.get('dietary_requirements', 'None'),
        'accommodation_needed': 'Yes' if registration_details.get('accommodation_needed') else 'No',
        'payment_mode': registration_details.get('payment_mode', ''),
        'payment_done': 'Yes' if registration_details.get('payment_done') else 'No',
        'created_at': registration_details.get('created_at', ''),
    }
    return send_html_email(
        subject=f"New REF 2026 Registration - {registration_details.get('full_name', 'Unknown')}",
        template_name='emails/ref_registration_admin.html',
        context=context,
        recipient_list=[admin_email]
    )


def send_contact_reply_email(recipient_email, user_name, reply_message):
    """Send reply email from admin to user's contact query"""
    from django.utils.html import escape
    from core.graph_email import send_email_via_graph

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
    <body style="margin: 0; padding: 0; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <div style="max-width: 600px; margin: 40px auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);">
            <div style="background: #1e293b; padding: 40px 30px; text-align: center;">
                <h1 style="color: white; margin: 0; font-size: 28px; font-weight: 700;">Response to Your Query</h1>
                <p style="color: #94a3b8; margin: 10px 0 0 0; font-size: 16px;">India Chamber Team</p>
            </div>
            <div style="padding: 40px 30px;">
                <h2 style="color: #1e293b; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">Hello {escape(user_name)},</h2>
                <p style="color: #64748b; font-size: 16px; line-height: 1.6; margin: 0 0 30px 0;">
                    Thank you for contacting India Chamber. Here is our response to your query:
                </p>
                <div style="background: #f8fafc; padding: 20px; border-radius: 8px; border-left: 4px solid #2563eb; margin: 30px 0;">
                    <p style="color: #1e293b; margin: 0; line-height: 1.6; white-space: pre-wrap;">{escape(reply_message)}</p>
                </div>
                <p style="color: #64748b; font-size: 14px; line-height: 1.6; margin: 30px 0 0 0; text-align: center;">
                    If you have any further questions, feel free to reply to this email or contact us at
                    <a href="mailto:contact@ichamber.org" style="color: #2563eb; text-decoration: none; font-weight: 600;">contact@ichamber.org</a>
                </p>
            </div>
            <div style="background: #f1f5f9; padding: 30px; text-align: center; border-top: 1px solid #e2e8f0;">
                <p style="color: #64748b; font-size: 14px; margin: 0 0 10px 0; font-weight: 600;">India Chamber Team</p>
                <p style="color: #94a3b8; font-size: 12px; margin: 0;">&copy; 2025 India Chamber. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

    try:
        sender = _get_sender()
        result = send_email_via_graph(sender, recipient_email, "Response from India Chamber", html_content)
        print(f"[EMAIL] Reply email {'sent' if result else 'FAILED'}: {recipient_email}")
        return result
    except Exception as e:
        print(f"[EMAIL] Error sending reply email: {e}")
        logger.error(f"Error sending reply email: {e}", exc_info=True)
        return False


def send_join_membership_user_email(recipient_email, membership_details):
    """Send membership confirmation email via MS Graph"""
    from core.graph_email import send_email_via_graph

    context = {
        'contact_name': membership_details.get('contact_name', ''),
        'contact_title': membership_details.get('contact_title', ''),
        'contact_email': membership_details.get('contact_email', ''),
        'contact_phone': membership_details.get('contact_phone', ''),
        'org_name': membership_details.get('org_name', ''),
        'org_industry': membership_details.get('org_industry', ''),
        'org_size': membership_details.get('org_size', ''),
        'org_turnover': membership_details.get('org_turnover', ''),
        'membership_tier_name': membership_details.get('membership_tier_name', ''),
        'membership_price': membership_details.get('membership_price', ''),
        'membership_category': membership_details.get('membership_category', ''),
        'benefits_list': membership_details.get('benefits_list', []),
        'admin_email': getattr(settings, 'ADMIN_EMAIL', 'contact@ichamber.org'),
    }

    try:
        html_content = render_to_string('emails/join_membership_user.html', context)
        sender = _get_sender()

        # Try PDF receipt attachment
        attachments = []
        try:
            from core.pdf_utils import generate_membership_receipt_pdf
            pdf_content = generate_membership_receipt_pdf(membership_details)
            tier_name = membership_details.get('membership_tier_name', 'Membership').replace(' ', '_')
            applicant_name = membership_details.get('contact_name', 'Applicant').replace(' ', '_')
            tier_name = ''.join(c for c in tier_name if c.isalnum() or c == '_')
            applicant_name = ''.join(c for c in applicant_name if c.isalnum() or c == '_')
            attachments.append({
                'name': f"India_Chamber_{tier_name}_Receipt_{applicant_name}.pdf",
                'content_bytes': pdf_content,
                'content_type': 'application/pdf',
            })
        except Exception as pdf_err:
            print(f"[EMAIL] PDF receipt skipped: {pdf_err}")

        result = send_email_via_graph(
            sender, recipient_email,
            "Your Membership Application to India Chamber",
            html_content,
            attachments=attachments if attachments else None
        )
        print(f"[EMAIL] Membership email {'sent' if result else 'FAILED'}: {recipient_email}")
        return result

    except Exception as e:
        print(f"[EMAIL] Error sending membership email: {e}")
        logger.error(f"Error sending membership email: {e}", exc_info=True)
        return False


def send_join_membership_admin_email(admin_email, membership_details):
    """Send notification email to admin for new membership application"""
    context = {
        'contact_name': membership_details.get('contact_name', ''),
        'contact_title': membership_details.get('contact_title', ''),
        'contact_email': membership_details.get('contact_email', ''),
        'contact_phone': membership_details.get('contact_phone', ''),
        'contact_linkedin': membership_details.get('contact_linkedin', ''),
        'org_name': membership_details.get('org_name', ''),
        'org_industry': membership_details.get('org_industry', ''),
        'org_size': membership_details.get('org_size', ''),
        'org_turnover': membership_details.get('org_turnover', ''),
        'org_website': membership_details.get('org_website', ''),
        'org_description': membership_details.get('org_description', ''),
        'membership_tier_name': membership_details.get('membership_tier_name', ''),
        'membership_price': membership_details.get('membership_price', ''),
        'membership_category': membership_details.get('membership_category', ''),
        'membership_interests': membership_details.get('membership_interests', ''),
        'membership_motivation': membership_details.get('membership_motivation', ''),
        'membership_contribution': membership_details.get('membership_contribution', ''),
        'preferred_start_date': membership_details.get('preferred_start_date', ''),
        'referral_source': membership_details.get('referral_source', ''),
        'created_at': membership_details.get('created_at', ''),
    }
    return send_html_email(
        subject=f"New Membership Application - {membership_details.get('membership_tier_name', 'Unknown')}",
        template_name='emails/join_membership_admin.html',
        context=context,
        recipient_list=[admin_email]
    )
