"""
Database Status Checker for India Chamber
==========================================

Quick script to check your database status and statistics.

Usage:
    python check_database.py
"""

import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from Users.models import USER
from app.models import Contact, MembershipApplication, Faq
from platforms.models import REFRegistration, REFSummit, Platform
from newsletter.models import NewsletterSubscriber, Newsletter

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def main():
    print_header("INDIA CHAMBER DATABASE STATUS")

    # Database type
    from django.conf import settings
    db_engine = settings.DATABASES['default']['ENGINE']
    db_name = settings.DATABASES['default'].get('NAME', 'N/A')

    if 'postgresql' in db_engine:
        print("Database Type: PostgreSQL")
        print(f"Database Name: {db_name}")
    elif 'sqlite' in db_engine:
        print("Database Type: SQLite")
        print(f"Database File: {db_name}")

    print("\n" + "-"*60)

    # User statistics
    total_users = USER.objects.count()
    verified_users = USER.objects.filter(email_verified=True).count()
    admin_users = USER.objects.filter(is_staff=True).count()

    print("\nUSER STATISTICS:")
    print(f"  Total Users: {total_users}")
    print(f"  Email Verified: {verified_users}")
    print(f"  Admin Users: {admin_users}")

    if total_users > 0:
        print("\n  Recent Users:")
        for user in USER.objects.all().order_by('-date_joined')[:5]:
            org = user.organization or "No organization"
            print(f"    - {user.username} | {user.email} | {org}")
        if total_users > 5:
            print(f"    ...and {total_users - 5} more")

    # Contact queries
    total_contacts = Contact.objects.count()
    pending_contacts = Contact.objects.filter(status='pending').count()
    resolved_contacts = Contact.objects.filter(status='resolved').count()

    print("\n" + "-"*60)
    print("\nCONTACT QUERIES:")
    print(f"  Total Queries: {total_contacts}")
    print(f"  Pending: {pending_contacts}")
    print(f"  Resolved: {resolved_contacts}")

    if total_contacts > 0:
        print("\n  Recent Queries:")
        for contact in Contact.objects.all().order_by('-created_at')[:5]:
            print(f"    - {contact.full_name} | {contact.subject} | Status: {contact.status}")

    # Membership applications
    total_memberships = MembershipApplication.objects.count()
    pending_memberships = MembershipApplication.objects.filter(status='pending').count()
    approved_memberships = MembershipApplication.objects.filter(status='approved').count()
    active_memberships = MembershipApplication.objects.filter(status='active').count()

    print("\n" + "-"*60)
    print("\nMEMBERSHIP APPLICATIONS:")
    print(f"  Total Applications: {total_memberships}")
    print(f"  Pending Review: {pending_memberships}")
    print(f"  Approved: {approved_memberships}")
    print(f"  Active Members: {active_memberships}")

    if total_memberships > 0:
        print("\n  Recent Applications:")
        for app in MembershipApplication.objects.all().order_by('-created_at')[:5]:
            print(f"    - {app.contact_name} | {app.org_name} | {app.membership_tier_name} | Status: {app.status}")

    # REF registrations
    total_ref = REFRegistration.objects.count()

    print("\n" + "-"*60)
    print("\nREF SUMMIT REGISTRATIONS:")
    print(f"  Total Registrations: {total_ref}")

    if total_ref > 0:
        # Group by summit
        summits = REFSummit.objects.all()
        for summit in summits:
            reg_count = REFRegistration.objects.filter(summit=summit).count()
            if reg_count > 0:
                print(f"\n  {summit.title}:")
                print(f"    Total: {reg_count} registrations")

                # Show recent registrations
                for reg in REFRegistration.objects.filter(summit=summit).order_by('-created_at')[:3]:
                    payment_status = reg.payment_done or "Not specified"
                    print(f"    - {reg.full_name} | {reg.organization} | Payment: {payment_status}")

    # Newsletter subscribers
    total_subscribers = NewsletterSubscriber.objects.count()
    active_subscribers = NewsletterSubscriber.objects.filter(is_active=True, confirmed=True).count()

    print("\n" + "-"*60)
    print("\nNEWSLETTER SUBSCRIBERS:")
    print(f"  Total Subscribers: {total_subscribers}")
    print(f"  Active & Confirmed: {active_subscribers}")

    # Platforms
    total_platforms = Platform.objects.count()
    active_platforms = Platform.objects.filter(is_active=True).count()

    print("\n" + "-"*60)
    print("\nPLATFORMS:")
    print(f"  Total Platforms: {total_platforms}")
    print(f"  Active Platforms: {active_platforms}")

    if total_platforms > 0:
        print("\n  Available Platforms:")
        for platform in Platform.objects.filter(is_active=True).order_by('order')[:10]:
            print(f"    - {platform.name} ({platform.platform_type})")

    # FAQs
    total_faqs = Faq.objects.count()

    print("\n" + "-"*60)
    print("\nFAQs:")
    print(f"  Total FAQs: {total_faqs}")

    # Newsletters sent
    total_newsletters = Newsletter.objects.count()
    sent_newsletters = Newsletter.objects.filter(is_sent=True).count()

    print("\n" + "-"*60)
    print("\nNEWSLETTERS:")
    print(f"  Total Created: {total_newsletters}")
    print(f"  Sent: {sent_newsletters}")

    # Summary
    print("\n" + "="*60)
    print("SUMMARY:")
    print("="*60)
    print(f"  {total_users} Users")
    print(f"  {total_contacts} Contact Queries ({pending_contacts} pending)")
    print(f"  {total_memberships} Membership Applications ({active_memberships} active)")
    print(f"  {total_ref} REF Registrations")
    print(f"  {active_subscribers} Active Newsletter Subscribers")
    print(f"  {active_platforms} Active Platforms")
    print("="*60 + "\n")

    # Admin access info
    print("To view/manage this data:")
    print("  1. Run: python manage.py runserver")
    print("  2. Visit: http://127.0.0.1:8000/admin/")
    print("  3. Login with your admin credentials")
    print()

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\nError checking database: {e}")
        print("\nMake sure you've run migrations first:")
        print("  python manage.py migrate")
