#!/usr/bin/env python
"""
Email Configuration Test Script
Run this script to diagnose email sending issues
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings
from authentication.email_utils import send_verification_email


def test_email_configuration():
    """Test the email configuration and connectivity"""
    print("\n" + "="*60)
    print("📧 EMAIL CONFIGURATION TEST")
    print("="*60 + "\n")
    
    print("📋 Current Email Settings:")
    print(f"  EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"  EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"  EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"  EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"  EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    print(f"  EMAIL_TIMEOUT: {settings.EMAIL_TIMEOUT}")
    
    if settings.EMAIL_HOST_USER:
        print(f"  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER[:5]}...{settings.EMAIL_HOST_USER[-10:]}")
    else:
        print(f"  EMAIL_HOST_USER: ❌ NOT SET")
        
    if settings.EMAIL_HOST_PASSWORD:
        print(f"  EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD)} (length: {len(settings.EMAIL_HOST_PASSWORD)})")
    else:
        print(f"  EMAIL_HOST_PASSWORD: ❌ NOT SET")
        
    print(f"  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    print(f"  ADMIN_EMAIL: {settings.ADMIN_EMAIL}")
    print()
    
    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        print("❌ ERROR: Email credentials are not configured!")
        print("\n📝 To fix this, you need to set up SMTP credentials:")
        print("\n" + "="*60)
        print("RECOMMENDED FREE SMTP OPTIONS:")
        print("="*60)
        print("\n1. BREVO (Sendinblue) - Best Free Option")
        print("   • 300 emails/day FREE")
        print("   • Host: smtp-relay.sendinblue.com")
        print("   • Port: 587")
        print("   • Sign up: https://www.brevo.com/")
        print("\n2. Gmail App Password")
        print("   • Host: smtp.gmail.com")
        print("   • Port: 587")
        print("   • Need App Password (not regular password)")
        print("   • Guide: https://support.google.com/accounts/answer/185833")
        print("\n3. Resend (Developer-friendly)")
        print("   • 100 emails/day FREE")
        print("   • 3,000 emails/month FREE")
        print("   • Host: smtp.resend.com")
        print("   • Port: 587")
        print("   • Sign up: https://resend.com/")
        print("\n" + "="*60)
        print("TO SET UP (Add these to Secrets in Replit):")
        print("="*60)
        print("  EMAIL_HOST_USER=your-email@example.com")
        print("  EMAIL_HOST_PASSWORD=your-password-or-api-key")
        print("  (Optional) EMAIL_HOST=smtp.gmail.com")
        print("  (Optional) EMAIL_PORT=587")
        print("="*60 + "\n")
        return False
        
    print("✅ Email credentials are configured!\n")
    
    test_email = input("Enter an email address to send a test email (or press Enter to skip): ").strip()
    
    if not test_email:
        print("\n⏭️  Skipping test email send.")
        return True
        
    print(f"\n📤 Sending test email to: {test_email}...")
    
    try:
        result = send_verification_email(
            recipient_email=test_email,
            username="Test User",
            verification_link="https://ichamber.org/test-link"
        )
        
        if result:
            print("✅ Test email sent successfully!")
            print(f"   Check the inbox of {test_email}")
            return True
        else:
            print("❌ Test email failed to send (check logs above for details)")
            return False
            
    except Exception as e:
        print(f"❌ Error sending test email: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_email_configuration()
    
    print("\n" + "="*60)
    if success:
        print("✅ Email system is ready!")
    else:
        print("❌ Email system needs configuration")
    print("="*60 + "\n")
    
    sys.exit(0 if success else 1)
