#!/usr/bin/env python3
"""
Admin Password Reset Script (For Non-Tech CEO)
Run: python reset_admin_password.py
"""
import os
import sys
import secrets
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def generate_strong_password(length=16):
    """Generate a strong random password"""
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(chars) for _ in range(length))

def main():
    print("=" * 50)
    print("  ADMIN PASSWORD RESET")
    print("=" * 50)
    print()

    # List all superusers
    superusers = User.objects.filter(is_superuser=True)

    if not superusers.exists():
        print("No admin accounts found!")
        create = input("Create new admin? (y/n): ").strip().lower()
        if create == 'y':
            username = input("Username: ").strip()
            email = input("Email: ").strip()
            password = generate_strong_password()

            User.objects.create_superuser(username=username, email=email, password=password)
            print(f"\n✓ Admin created!")
            print(f"  Username: {username}")
            print(f"  Password: {password}")
            print(f"\n⚠️  SAVE THIS PASSWORD! It won't be shown again.")
        return

    print("Admin accounts found:")
    for i, user in enumerate(superusers, 1):
        print(f"  {i}. {user.username} ({user.email})")

    print()
    choice = input("Enter number to reset password (or 'q' to quit): ").strip()

    if choice.lower() == 'q':
        return

    try:
        idx = int(choice) - 1
        user = superusers[idx]
    except (ValueError, IndexError):
        print("Invalid choice!")
        return

    print(f"\nResetting password for: {user.username}")

    # Ask for password method
    print("\n1. Generate random strong password")
    print("2. Enter custom password")
    method = input("Choice [1]: ").strip() or '1'

    if method == '1':
        new_password = generate_strong_password()
    else:
        new_password = input("Enter new password (min 10 chars): ").strip()
        if len(new_password) < 10:
            print("Password too short! Must be at least 10 characters.")
            return

    user.set_password(new_password)
    user.save()

    print("\n" + "=" * 50)
    print("✓ PASSWORD RESET SUCCESSFUL!")
    print("=" * 50)
    print(f"\nUsername: {user.username}")
    print(f"New Password: {new_password}")
    print(f"\nAdmin URL: /icham-sec-portal/")
    print("\n⚠️  SAVE THIS PASSWORD SECURELY!")
    print("⚠️  DELETE this from terminal history!")

if __name__ == "__main__":
    main()
