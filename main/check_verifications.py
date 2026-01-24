import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from authentication.models import EmailVerification
from django.utils import timezone

print("\n=== All Email Verification Records ===\n")
evs = EmailVerification.objects.all().order_by('-created_at')
for i, ev in enumerate(evs, 1):
    print(f"{i}. Email: {ev.user.email}")
    print(f"   Created: {ev.created_at}")
    print(f"   Expires: {ev.expires_at}")
    print(f"   Time left: {ev.expires_at - timezone.now()}")
    print(f"   Verification record verified: {ev.is_verified}")
    print(f"   User account verified: {ev.user.email_verified}")
    print(f"   Token: {ev.token}")
    print()
