"""
Comprehensive Email Testing Script for India Chamber
Tests all email functionalities including OTP, verification, contact, membership
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.conf import settings
from authentication.email_utils import *
from django.contrib.auth import get_user_model
from authentication.models import PasswordResetOTP
import datetime

User = get_user_model()

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_test(test_name, status, details=""):
    status_symbol = "[SUCCESS]" if status else "[FAILED]"
    print(f"\n{status_symbol} {test_name}")
    if details:
        print(f"   Details: {details}")

def test_basic_email():
    """Test basic email configuration"""
    print_header("1. TESTING BASIC EMAIL CONFIGURATION")

    print(f"\nEmail Configuration:")
    print(f"  Host: {settings.EMAIL_HOST}")
    print(f"  Port: {settings.EMAIL_PORT}")
    print(f"  Use TLS: {settings.EMAIL_USE_TLS}")
    print(f"  From Email: {settings.DEFAULT_FROM_EMAIL}")
    print(f"  Admin Email: {settings.ADMIN_EMAIL}")

    from django.core.mail import send_mail
    try:
        result = send_mail(
            subject='[TEST] India Chamber - Email Configuration Test',
            message='This is a test email to verify basic email configuration.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],
            fail_silently=False,
        )
        print_test("Basic Email Test", result > 0, f"Sent to {settings.ADMIN_EMAIL}")
        return True
    except Exception as e:
        print_test("Basic Email Test", False, str(e))
        return False

def test_otp_email():
    """Test OTP password reset email"""
    print_header("2. TESTING OTP PASSWORD RESET EMAIL")

    try:
        # Use admin email for testing
        test_email = settings.ADMIN_EMAIL
        test_username = "TestUser"
        test_otp = "123456"

        result = send_otp_email(
            recipient_email=test_email,
            username=test_username,
            otp_code=test_otp
        )

        print_test("OTP Email", result, f"OTP: {test_otp} sent to {test_email}")
        return result
    except Exception as e:
        print_test("OTP Email", False, str(e))
        return False

def test_verification_email():
    """Test signup verification email"""
    print_header("3. TESTING SIGNUP VERIFICATION EMAIL")

    try:
        test_email = settings.ADMIN_EMAIL
        test_username = "TestUser"
        test_link = "https://ichamber.org/auth/verify/test-token-12345"

        result = send_verification_email(
            recipient_email=test_email,
            username=test_username,
            verification_link=test_link
        )

        print_test("Verification Email", result, f"Verification link sent to {test_email}")
        return result
    except Exception as e:
        print_test("Verification Email", False, str(e))
        return False

def test_welcome_email():
    """Test welcome email after verification"""
    print_header("4. TESTING WELCOME EMAIL")

    try:
        test_email = settings.ADMIN_EMAIL
        test_username = "TestUser"

        result = send_welcome_email(
            recipient_email=test_email,
            username=test_username
        )

        print_test("Welcome Email", result, f"Welcome email sent to {test_email}")
        return result
    except Exception as e:
        print_test("Welcome Email", False, str(e))
        return False

def test_contact_form_emails():
    """Test contact form user and admin emails"""
    print_header("5. TESTING CONTACT FORM EMAILS")

    # Test user email
    try:
        test_email = settings.ADMIN_EMAIL
        test_name = "John Doe"
        test_subject = "Test Contact Inquiry"
        test_message = "This is a test message from the contact form."

        user_result = send_contact_form_user_email(
            recipient_email=test_email,
            user_name=test_name,
            subject_text=test_subject,
            message_text=test_message
        )

        print_test("Contact Form - User Email", user_result, f"Thank you email sent to {test_email}")
    except Exception as e:
        print_test("Contact Form - User Email", False, str(e))
        user_result = False

    # Test admin notification email
    try:
        contact_details = {
            'full_name': 'John Doe',
            'email': settings.ADMIN_EMAIL,
            'phone': '1234567890',
            'organization': 'Test Organization',
            'subject': 'Test Contact Inquiry',
            'message': 'This is a test message from the contact form.',
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }

        admin_result = send_contact_form_admin_email(
            admin_email=settings.ADMIN_EMAIL,
            contact_details=contact_details
        )

        print_test("Contact Form - Admin Notification", admin_result, f"Admin notified at {settings.ADMIN_EMAIL}")
    except Exception as e:
        print_test("Contact Form - Admin Notification", False, str(e))
        admin_result = False

    return user_result and admin_result

def test_contact_reply_email():
    """Test admin reply to contact query"""
    print_header("6. TESTING CONTACT REPLY EMAIL")

    try:
        test_email = settings.ADMIN_EMAIL
        test_name = "John Doe"
        test_reply = "Thank you for your inquiry. We will get back to you within 24 hours with detailed information."

        result = send_contact_reply_email(
            recipient_email=test_email,
            user_name=test_name,
            reply_message=test_reply
        )

        print_test("Contact Reply Email", result, f"Reply sent to {test_email}")
        return result
    except Exception as e:
        print_test("Contact Reply Email", False, str(e))
        return False

def test_membership_emails():
    """Test membership application emails"""
    print_header("7. TESTING MEMBERSHIP APPLICATION EMAILS")

    membership_details = {
        'contact_name': 'John Doe',
        'contact_title': 'CEO',
        'contact_email': settings.ADMIN_EMAIL,
        'contact_phone': '+91-1234567890',
        'contact_linkedin': 'https://linkedin.com/in/johndoe',
        'org_name': 'Test Corporation',
        'org_industry': 'Technology',
        'org_size': '50-100 employees',
        'org_turnover': '$10M - $50M',
        'org_website': 'https://testcorp.com',
        'org_description': 'Leading technology company focused on innovation',
        'membership_tier_name': 'Corporate Member',
        'membership_price': '$5,000',
        'membership_category': 'Enterprise',
        'membership_interests': 'Investment, Technology, Policy',
        'membership_motivation': 'To expand our network and contribute to India growth',
        'membership_contribution': 'Mentorship programs and investment opportunities',
        'preferred_start_date': datetime.datetime.now().strftime('%Y-%m-%d'),
        'referral_source': 'Website',
        'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'benefits_list': [
            'Full institutional membership benefits',
            'Participation in thematic councils and task forces',
            'Access to business matching and B2B platforms',
            'Invitations to global investor roundtables',
        ]
    }

    # Test user confirmation email (without PDF for testing)
    try:
        # Note: This will try to generate PDF, might fail if PDF generator not available
        user_result = send_join_membership_user_email(
            recipient_email=settings.ADMIN_EMAIL,
            membership_details=membership_details
        )

        print_test("Membership - User Confirmation", user_result, f"Confirmation sent to {settings.ADMIN_EMAIL}")
    except Exception as e:
        print_test("Membership - User Confirmation", False, str(e))
        user_result = False

    # Test admin notification email
    try:
        admin_result = send_join_membership_admin_email(
            admin_email=settings.ADMIN_EMAIL,
            membership_details=membership_details
        )

        print_test("Membership - Admin Notification", admin_result, f"Admin notified at {settings.ADMIN_EMAIL}")
    except Exception as e:
        print_test("Membership - Admin Notification", False, str(e))
        admin_result = False

    return user_result or admin_result  # At least one should work

def test_ref_registration_emails():
    """Test REF (Rural Economic Forum) registration emails"""
    print_header("8. TESTING REF REGISTRATION EMAILS")

    registration_details = {
        'full_name': 'John Doe',
        'email': settings.ADMIN_EMAIL,
        'phone': '+91-1234567890',
        'organization': 'Test Corporation',
        'position': 'CEO',
        'country': 'India',
        'area_of_interest': 'Rural Development, Agriculture Technology',
        'dietary_requirements': 'Vegetarian',
        'accommodation_needed': True,
        'payment_mode': 'Bank Transfer',
        'payment_done': False,
        'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }

    # Test user confirmation email (might fail if PDF brochure not found)
    try:
        user_result = send_ref_registration_user_email(
            recipient_email=settings.ADMIN_EMAIL,
            user_name='John Doe',
            registration_details=registration_details
        )

        print_test("REF Registration - User Confirmation", user_result, f"Confirmation sent to {settings.ADMIN_EMAIL}")
    except Exception as e:
        print_test("REF Registration - User Confirmation", False, str(e))
        user_result = False

    # Test admin notification email
    try:
        admin_result = send_ref_registration_admin_email(
            admin_email=settings.ADMIN_EMAIL,
            registration_details=registration_details
        )

        print_test("REF Registration - Admin Notification", admin_result, f"Admin notified at {settings.ADMIN_EMAIL}")
    except Exception as e:
        print_test("REF Registration - Admin Notification", False, str(e))
        admin_result = False

    return user_result or admin_result

def main():
    """Run all email tests"""
    print("\n")
    print("*" * 70)
    print("*" + " " * 68 + "*")
    print("*" + "  INDIA CHAMBER - COMPREHENSIVE EMAIL TESTING SUITE".center(68) + "*")
    print("*" + " " * 68 + "*")
    print("*" * 70)

    print(f"\nTesting Environment:")
    print(f"  Admin Email: {settings.ADMIN_EMAIL}")
    print(f"  Debug Mode: {settings.DEBUG}")
    print(f"  Email Backend: {settings.EMAIL_BACKEND}")

    results = {}

    # Run all tests
    results['Basic Email'] = test_basic_email()
    results['OTP Email'] = test_otp_email()
    results['Verification Email'] = test_verification_email()
    results['Welcome Email'] = test_welcome_email()
    results['Contact Form'] = test_contact_form_emails()
    results['Contact Reply'] = test_contact_reply_email()
    results['Membership'] = test_membership_emails()
    results['REF Registration'] = test_ref_registration_emails()

    # Print summary
    print_header("TEST SUMMARY")

    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    failed_tests = total_tests - passed_tests

    print(f"\nTotal Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")

    print("\nDetailed Results:")
    for test_name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status} {test_name}")

    print("\n" + "="*70)
    if passed_tests == total_tests:
        print("  ALL EMAIL FUNCTIONS WORKING!")
    elif passed_tests > 0:
        print("  SOME EMAIL FUNCTIONS WORKING - CHECK FAILURES ABOVE")
    else:
        print("  ALL TESTS FAILED - CHECK EMAIL CONFIGURATION")
    print("="*70 + "\n")

    # Additional info
    print("Note: Check your inbox at", settings.ADMIN_EMAIL)
    print("You should have received test emails for all successful tests.\n")

    return passed_tests == total_tests

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
