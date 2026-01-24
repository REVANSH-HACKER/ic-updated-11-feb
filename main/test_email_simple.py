"""
Simple email test script for India Chamber website
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_email():
    try:
        print("Testing email configuration...")
        print(f"Email Host: {settings.EMAIL_HOST}")
        print(f"Email Port: {settings.EMAIL_PORT}")
        print(f"Email User: {settings.EMAIL_HOST_USER}")
        print(f"Email From: {settings.DEFAULT_FROM_EMAIL}")

        result = send_mail(
            subject='Test Email from India Chamber',
            message='This is a test email to verify email functionality is working correctly.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],
            fail_silently=False,
        )

        if result:
            print(f"\n[SUCCESS] Email sent successfully to {settings.ADMIN_EMAIL}")
            return True
        else:
            print("\n[FAILED] Email sending failed")
            return False

    except Exception as e:
        print(f"\n[ERROR] Error sending email: {str(e)}")
        return False

if __name__ == '__main__':
    test_email()
