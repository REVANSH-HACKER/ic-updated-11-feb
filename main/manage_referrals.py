#!/usr/bin/env python3
"""
Referral Code Management Script for Non-Tech Admin
Run: python manage_referrals.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from app.models import ReferralCode

def main():
    while True:
        print("\n" + "="*50)
        print("  REFERRAL CODE MANAGER")
        print("="*50)
        print("1. Create New Referral Code")
        print("2. View All Active Codes")
        print("3. Search Code")
        print("4. Deactivate Code")
        print("5. Activate Code")
        print("6. Exit")

        choice = input("\nChoice [1-6]: ").strip()

        if choice == '1':
            print("\nType: 1=Member, 2=Partner, 3=Governance")
            t = input("Select type [1]: ").strip() or '1'
            types = {'1': 'member', '2': 'partner', '3': 'governance'}
            ref_type = types.get(t, 'member')

            name = input("Owner Name: ").strip()
            email = input("Owner Email: ").strip()
            max_uses = input("Max Uses (0=unlimited) [0]: ").strip() or '0'

            code = ReferralCode.objects.create(
                referral_type=ref_type,
                owner_name=name,
                owner_email=email,
                max_uses=int(max_uses)
            )
            print(f"\n✓ Created: {code.code}")
            print(f"  Share this code with {name}")

        elif choice == '2':
            codes = ReferralCode.objects.filter(is_active=True)[:20]
            print(f"\n{'CODE':<20} {'TYPE':<12} {'OWNER':<25} {'USED'}")
            print("-"*70)
            for c in codes:
                print(f"{c.code:<20} {c.referral_type:<12} {c.owner_name[:24]:<25} {c.times_used}")

        elif choice == '3':
            q = input("Enter code or name: ").strip()
            codes = ReferralCode.objects.filter(code__icontains=q) | ReferralCode.objects.filter(owner_name__icontains=q)
            for c in codes[:10]:
                print(f"{c.code} - {c.owner_name} - {'Active' if c.is_active else 'Inactive'}")

        elif choice == '4':
            code = input("Enter code to deactivate: ").strip().upper()
            try:
                c = ReferralCode.objects.get(code=code)
                c.status = 'inactive'
                c.is_active = False
                c.save()
                print(f"✓ Deactivated: {code}")
            except:
                print("Code not found")

        elif choice == '5':
            code = input("Enter code to activate: ").strip().upper()
            try:
                c = ReferralCode.objects.get(code=code)
                c.status = 'active'
                c.is_active = True
                c.save()
                print(f"✓ Activated: {code}")
            except:
                print("Code not found")

        elif choice == '6':
            print("Bye!")
            break

if __name__ == "__main__":
    main()
