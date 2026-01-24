"""
Automated Django Superuser Creation Script
Pre-configured credentials for IChamber
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Pre-configured admin credentials
ADMIN_USERNAME = 'admin'
ADMIN_EMAIL = 'admin@ichamber.org'
ADMIN_PASSWORD = 'Icham-admin-Nitya'

def create_superuser():
    """Create superuser if it doesn't exist"""
    try:
        if User.objects.filter(username=ADMIN_USERNAME).exists():
            print(f"✅ Superuser '{ADMIN_USERNAME}' already exists!")
            # Update password in case it changed
            user = User.objects.get(username=ADMIN_USERNAME)
            user.set_password(ADMIN_PASSWORD)
            user.save()
            print(f"✅ Password updated for '{ADMIN_USERNAME}'")
        else:
            User.objects.create_superuser(
                username=ADMIN_USERNAME,
                email=ADMIN_EMAIL,
                password=ADMIN_PASSWORD
            )
            print(f"✅ Superuser '{ADMIN_USERNAME}' created successfully!")
        
        print(f"\n📋 Admin Credentials:")
        print(f"   URL: https://ichamber.org/icham-sec-portal/")
        print(f"   Username: {ADMIN_USERNAME}")
        print(f"   Email: {ADMIN_EMAIL}")
        print(f"   Password: {ADMIN_PASSWORD}")
        
    except Exception as e:
        print(f"❌ Error creating superuser: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("IChamber Superuser Creation")
    print("=" * 50)
    create_superuser()
    print("=" * 50)
