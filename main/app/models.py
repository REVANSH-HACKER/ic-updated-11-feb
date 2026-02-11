from django.db import models
from Users.models import USER
import secrets
import string
import hashlib
from django.utils import timezone
from django.core.cache import cache

# Create your models here.

# ============================================
# ENHANCED REFERRAL CODE SYSTEM WITH SECURITY
# ============================================

class ReferralCode(models.Model):
    """
    Enhanced Referral Code System
    - Types: Member, Partner, Governance
    - Secure hashing for verification
    - Full admin control
    - Rate limiting support
    """

    # Referral Code Types
    REFERRAL_TYPE_CHOICES = [
        ('president', 'President'),
        ('consultant', 'Consultant'),
        ('partner', 'Partner'),
        ('governance', 'Governance'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('revoked', 'Revoked'),
        ('expired', 'Expired'),
    ]

    # Type of referral (Member/Partner/Governance)
    referral_type = models.CharField(max_length=20, choices=REFERRAL_TYPE_CHOICES, default='consultant',
                                     db_index=True, verbose_name="Referral Type")

    # The person who owns this referral code (optional for partner/governance)
    owner_user = models.ForeignKey(USER, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='referral_codes', verbose_name="Owner (User)")

    # For Partner/Governance - store name directly if no user account
    owner_name = models.CharField(max_length=300, verbose_name="Owner Name",
                                  help_text="Name of the person (required for Partner/Governance)")
    owner_email = models.EmailField(max_length=300, blank=True, null=True, verbose_name="Owner Email")
    owner_phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Owner Phone")
    owner_designation = models.CharField(max_length=200, blank=True, null=True, verbose_name="Designation")

    # The visible referral code (e.g., "IC-M-A7K9X2M4" for member, "IC-P-..." for partner)
    code = models.CharField(max_length=25, unique=True, db_index=True, verbose_name="Referral Code")

    # Secure hash of the code for verification (SHA-256)
    code_hash = models.CharField(max_length=64, db_index=True, verbose_name="Code Hash (Security)")

    # Status and Control
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', db_index=True)
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    # Usage limits
    max_uses = models.PositiveIntegerField(default=0, verbose_name="Max Uses (0 = unlimited)")
    times_used = models.PositiveIntegerField(default=0, verbose_name="Times Used")

    # Expiry (optional)
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Expiry Date")

    # Admin tracking
    created_by = models.ForeignKey(USER, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_referral_codes', verbose_name="Created By")
    revoked_by = models.ForeignKey(USER, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='revoked_referral_codes', verbose_name="Revoked By")
    revoked_at = models.DateTimeField(null=True, blank=True, verbose_name="Revoked At")
    revoke_reason = models.TextField(blank=True, null=True, verbose_name="Revoke Reason")

    # Notes for admin
    admin_notes = models.TextField(blank=True, null=True, verbose_name="Admin Notes")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Generate code if not exists
        if not self.code:
            self.code = self.generate_unique_code(self.referral_type)

        # Always update hash when code changes
        self.code_hash = self.hash_code(self.code)

        # Auto-set is_active based on status
        self.is_active = self.status == 'active'

        super().save(*args, **kwargs)

    @staticmethod
    def generate_unique_code(referral_type='consultant'):
        """Generate a unique, cryptographically secure referral code"""
        # Prefix based on type: IC-PD (president), IC-CT (consultant), IC-PT (partner), IC-GV (governance)
        type_prefix = {
            'president': 'IC-PD',
            'consultant': 'IC-CT',
            'partner': 'IC-PT',
            'governance': 'IC-GV',
        }.get(referral_type, 'IC-CT')

        while True:
            # 10 random characters for extra security
            random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
            code = f"{type_prefix}-{random_part}"

            if not ReferralCode.objects.filter(code=code).exists():
                return code

    @staticmethod
    def hash_code(code):
        """Create SHA-256 hash of the code for secure verification"""
        # Add salt for extra security
        salt = "IChamber_Referral_2024_SecureSalt"
        salted_code = f"{salt}{code.upper()}{salt}"
        return hashlib.sha256(salted_code.encode()).hexdigest()

    def verify_code(self, input_code):
        """Securely verify if input code matches (timing-attack safe)"""
        input_hash = self.hash_code(input_code.upper())
        return secrets.compare_digest(self.code_hash, input_hash)

    def is_valid(self):
        """Check if referral code is valid for use"""
        # Check status
        if self.status != 'active' or not self.is_active:
            return False, "This referral code is not active"

        # Check expiry
        if self.expires_at and timezone.now() > self.expires_at:
            self.status = 'expired'
            self.is_active = False
            self.save(update_fields=['status', 'is_active', 'updated_at'])
            return False, "This referral code has expired"

        # Check usage limit
        if self.max_uses > 0 and self.times_used >= self.max_uses:
            return False, "This referral code has reached its usage limit"

        return True, "Valid"

    def increment_usage(self):
        """Atomically increment usage count to prevent race conditions"""
        from django.db.models import F
        from django.db import transaction
        with transaction.atomic():
            type(self).objects.filter(pk=self.pk).update(
                times_used=F('times_used') + 1,
                updated_at=timezone.now()
            )
            self.refresh_from_db()

    def revoke(self, revoked_by_user, reason=""):
        """Revoke this referral code"""
        self.status = 'revoked'
        self.is_active = False
        self.revoked_by = revoked_by_user
        self.revoked_at = timezone.now()
        self.revoke_reason = reason
        self.save()

    def get_owner_display_name(self):
        """Get display name of owner"""
        if self.owner_user:
            return self.owner_user.get_full_name() or self.owner_user.username
        return self.owner_name or "Unknown"

    def __str__(self):
        type_label = dict(self.REFERRAL_TYPE_CHOICES).get(self.referral_type, 'Unknown')
        return f"{self.code} ({type_label}) - {self.get_owner_display_name()}"

    class Meta:
        verbose_name = "Referral Code"
        verbose_name_plural = "Referral Codes"
        ordering = ['-created_at']


class ReferralValidationAttempt(models.Model):
    """
    Track all referral code validation attempts for security
    - Rate limiting
    - Fraud detection
    - Audit trail
    """
    ip_address = models.GenericIPAddressField(db_index=True)
    code_attempted = models.CharField(max_length=50)  # Store attempted code (could be invalid)
    code_hash_attempted = models.CharField(max_length=64)  # Hash of attempted code
    was_valid = models.BooleanField(default=False)
    referral_code = models.ForeignKey(ReferralCode, on_delete=models.SET_NULL, null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    failure_reason = models.CharField(max_length=200, blank=True, null=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Referral Validation Attempt"
        verbose_name_plural = "Referral Validation Attempts"
        ordering = ['-attempted_at']
        indexes = [
            models.Index(fields=['ip_address', 'attempted_at']),
        ]

    @classmethod
    def check_rate_limit(cls, ip_address, max_attempts=10, window_minutes=15):
        """
        Check if IP has exceeded rate limit
        Returns: (is_allowed, remaining_attempts, reset_time)
        """
        cache_key = f"referral_rate_limit_{ip_address}"
        attempts = cache.get(cache_key, 0)

        if attempts >= max_attempts:
            # Check database for actual count in window
            window_start = timezone.now() - timezone.timedelta(minutes=window_minutes)
            db_attempts = cls.objects.filter(
                ip_address=ip_address,
                attempted_at__gte=window_start
            ).count()

            if db_attempts >= max_attempts:
                return False, 0, window_minutes

        return True, max_attempts - attempts, 0

    @classmethod
    def log_attempt(cls, ip_address, code, was_valid, referral_code=None, user_agent=None, failure_reason=None):
        """Log a validation attempt and update rate limit counter"""
        # Create log entry
        cls.objects.create(
            ip_address=ip_address,
            code_attempted=code[:50] if code else "",  # Truncate for safety
            code_hash_attempted=ReferralCode.hash_code(code) if code else "",
            was_valid=was_valid,
            referral_code=referral_code,
            user_agent=user_agent[:500] if user_agent else None,  # Truncate
            failure_reason=failure_reason
        )

        # Update rate limit counter in cache
        cache_key = f"referral_rate_limit_{ip_address}"
        attempts = cache.get(cache_key, 0)
        cache.set(cache_key, attempts + 1, 15 * 60)  # 15 minute window


class ReferralUsage(models.Model):
    """
    Track each successful usage of a referral code
    - Links referral code to membership application
    - Complete audit trail
    """
    referral_code = models.ForeignKey(ReferralCode, on_delete=models.CASCADE, related_name='usages')
    membership_application = models.OneToOneField('MembershipApplication', on_delete=models.CASCADE,
                                                   related_name='referral_usage', null=True, blank=True)

    # Store applicant info (preserved even if application deleted)
    applicant_name = models.CharField(max_length=300, verbose_name="Applicant Name")
    applicant_email = models.EmailField(max_length=300, verbose_name="Applicant Email")
    applicant_phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Applicant Phone")

    # Security info
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)

    # Timestamps
    used_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.referral_code.code} used by {self.applicant_name}"

    class Meta:
        verbose_name = "Referral Usage"
        verbose_name_plural = "Referral Usages"
        ordering = ['-used_at']


class Faq(models.Model):
    question = models.CharField(max_length=1000)
    answer = models.TextField()
    answered_by = models.ForeignKey(USER,on_delete=models.SET_NULL,null=True,blank=True )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.question} {self.created_at}"




class Contact(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]

    full_name  = models.CharField(max_length=500)
    email = models.EmailField(max_length=500, db_index=True)  # FIXED: Changed from CharField to EmailField
    phone  = models.CharField(max_length=50, db_index=True)  # FIXED: Changed from IntegerField to CharField (supports +, -, etc.)
    organization = models.CharField(max_length=1000)
    subject = models.CharField(max_length = 500)
    message = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_reply = models.TextField(blank=True, null=True, help_text="Enter your reply here. When saved, an email will be sent to the user.")
    replied_at = models.DateTimeField(blank=True, null=True)
    replied_by = models.ForeignKey(USER, on_delete=models.SET_NULL, null=True, blank=True, related_name='contact_replies')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} - {self.subject}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Contact Query"
        verbose_name_plural = "Contact Queries"


class MembershipApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('payment_pending', 'Payment Pending'),
        ('active', 'Active Member'),
    ]

    MEMBERSHIP_CATEGORY_CHOICES = [
        ('Enterprise', 'Enterprise Memberships'),
        ('Global', 'Global Memberships'),
        ('Knowledge', 'Knowledge & Mission Affiliates'),
    ]

    MEMBERSHIP_SCOPE_CHOICES = [
        ('national', 'National'),
        ('international', 'International'),
    ]

    # Membership Scope (National vs International)
    membership_scope = models.CharField(max_length=20, choices=MEMBERSHIP_SCOPE_CHOICES, default='national',
                                         db_index=True, verbose_name="Membership Scope",
                                         help_text="National members must upload documents. International members accept privacy policy.")

    # Privacy Policy (for International members)
    privacy_policy_accepted = models.BooleanField(default=False, verbose_name="Privacy Policy Accepted",
                                                    help_text="International members must accept privacy policy")

    # Contact Information
    contact_name = models.CharField(max_length=300, verbose_name="Full Name")
    contact_title = models.CharField(max_length=200, verbose_name="Designation/Title")
    contact_email = models.EmailField(max_length=300, db_index=True, verbose_name="Email Address")
    contact_phone = models.CharField(max_length=50, verbose_name="Phone Number")
    contact_linkedin = models.URLField(max_length=500, blank=True, null=True, verbose_name="LinkedIn Profile")

    # Organization Details
    org_name = models.CharField(max_length=500, verbose_name="Organization Name")
    org_industry = models.CharField(max_length=200, verbose_name="Industry Sector")
    org_size = models.CharField(max_length=100, verbose_name="Organization Size")
    org_turnover = models.CharField(max_length=100, blank=True, null=True, verbose_name="Annual Turnover")
    org_website = models.URLField(max_length=500, blank=True, null=True, verbose_name="Organization Website")
    org_description = models.TextField(verbose_name="Organization Description")

    # Membership Details
    membership_tier_name = models.CharField(max_length=200, verbose_name="Membership Tier")
    membership_price = models.CharField(max_length=100, verbose_name="Membership Fee")
    membership_category = models.CharField(max_length=50, choices=MEMBERSHIP_CATEGORY_CHOICES, verbose_name="Membership Category")

    # Preferences
    membership_interests = models.TextField(verbose_name="Areas of Interest", help_text="Comma-separated interests")
    membership_motivation = models.TextField(verbose_name="Motivation for Joining")
    membership_contribution = models.TextField(blank=True, null=True, verbose_name="Planned Contribution")
    preferred_start_date = models.DateField(blank=True, null=True, verbose_name="Preferred Start Date")
    referral_source = models.CharField(max_length=100, blank=True, null=True, verbose_name="Referral Source")

    # Referral Details
    has_referral_code = models.BooleanField(default=False, verbose_name="Has Referral Code")
    referral_code_used = models.CharField(max_length=100, blank=True, null=True, verbose_name="Referral Code Used")
    referred_by = models.ForeignKey(ReferralCode, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='referred_applications', verbose_name="Referred By")
    referral_type = models.CharField(max_length=100, blank=True, null=True, verbose_name="Referrer Type",
                                     help_text="e.g., Member, Partner, Official")
    referrer_name = models.CharField(max_length=300, blank=True, null=True, verbose_name="Referrer Name")

    # Document Uploads (PDF only)
    def document_upload_path(instance, filename):
        # Save documents in media/membership_docs/org_name/filename
        import os
        org_name = instance.org_name.replace(' ', '_')[:50] if instance.org_name else 'unknown'
        return f'membership_docs/{org_name}/{filename}'

    balance_sheet = models.FileField(upload_to='membership_docs/', blank=True, null=True,
                                     verbose_name="Latest Balance Sheet (PDF)",
                                     help_text="Upload latest balance sheet in PDF format only")
    incorporation_certificate = models.FileField(upload_to='membership_docs/', blank=True, null=True,
                                                  verbose_name="Incorporation Certificate (PDF)",
                                                  help_text="Upload incorporation certificate in PDF format only")
    tax_certificate = models.FileField(upload_to='membership_docs/', blank=True, null=True,
                                       verbose_name="Latest Tax Certificate (PDF)",
                                       help_text="Upload latest tax certificate in PDF format only")

    # Agreements
    terms_agreed = models.BooleanField(default=False, verbose_name="Terms Agreed")
    communications_consent = models.BooleanField(default=False, verbose_name="Communications Consent")

    # Status and Tracking
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending', db_index=True)
    admin_notes = models.TextField(blank=True, null=True, verbose_name="Admin Notes")
    reviewed_by = models.ForeignKey(USER, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_memberships')
    reviewed_at = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.contact_name} - {self.membership_tier_name} ({self.status})"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Membership Application"
        verbose_name_plural = "Membership Applications"







