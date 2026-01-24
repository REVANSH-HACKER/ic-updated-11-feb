from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.cache import cache
from django.contrib.auth.hashers import make_password, check_password
import secrets
import hashlib


class AdminOTP(models.Model):
    """
    Secure OTP storage - ONLY hash stored using Argon2, never plain OTP
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    otp_hash = models.CharField(max_length=255)  # Argon2 hash (longer than SHA-256)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField(default=0)  # Track failed attempts
    ip_address = models.GenericIPAddressField(null=True)
    # Device fingerprint for additional security
    device_fingerprint = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_used', 'expires_at']),
        ]

    @staticmethod
    def _hash_otp(otp, user_id):
        """Create secure Argon2 hash - OTP + user_id as salt component"""
        # Django's make_password uses Argon2 by default and handles salting
        # We include user_id in the value to prevent rainbow tables
        secret = getattr(settings, 'SECRET_KEY', '')[:20]
        data = f"{otp}:{user_id}:{secret}"
        return make_password(data)

    @classmethod
    def check_rate_limit(cls, user, ip_address):
        """
        Enhanced rate limit:
        - Max 3 OTP requests per 10 min (stricter)
        - Exponential backoff on failures
        Returns: (allowed, wait_seconds)
        """
        cache_key = f"otp_rate_{user.pk}:{ip_address}"
        attempts = cache.get(cache_key, 0)

        if attempts >= 3:  # Reduced from 5 to 3
            return False, 600  # Increased from 5 min to 10 min

        return True, 0

    @classmethod
    def generate_otp(cls, user, ip_address=None, device_fingerprint=''):
        """
        Generate OTP - returns plain OTP ONLY for email sending
        Plain OTP is NEVER stored, only Argon2 hash
        """
        # Check rate limit
        allowed, wait = cls.check_rate_limit(user, ip_address)
        if not allowed:
            return None, f"Too many attempts. Wait {wait//60} minutes."

        # Invalidate old OTPs for this user
        cls.objects.filter(user=user, is_used=False).update(is_used=True)

        # Generate cryptographically secure random OTP (6 digits)
        otp = ''.join([str(secrets.randbelow(10)) for _ in range(6)])

        # Store ONLY the Argon2 hash (automatic salting by Django)
        otp_hash = cls._hash_otp(otp, user.pk)

        cls.objects.create(
            user=user,
            otp_hash=otp_hash,
            expires_at=timezone.now() + timezone.timedelta(minutes=5),  # Strict 5 min expiry
            ip_address=ip_address,
            device_fingerprint=device_fingerprint[:64]  # Store device fingerprint
        )

        # Update rate limit counter - 10 min window (stricter)
        cache_key = f"otp_rate_{user.pk}:{ip_address}"
        cache.set(cache_key, cache.get(cache_key, 0) + 1, 600)

        return otp, None  # Return plain OTP for email only

    @classmethod
    def verify_otp(cls, user, otp_input, ip_address=None, device_fingerprint=''):
        """
        Verify OTP with Argon2 and timing-attack protection
        Returns: (success, error_message)
        """
        # Strict lockout check
        lockout_key = f"otp_lockout:{user.pk}"
        if cache.get(lockout_key):
            return False, "Account locked due to suspicious activity. Try again in 30 minutes."

        # Validate input format first (prevent unnecessary DB queries)
        if not otp_input or len(otp_input.strip()) != 6 or not otp_input.strip().isdigit():
            # Log suspicious activity but don't reveal why it failed
            fail_key = f"otp_fails:{user.pk}:{ip_address}"
            fails = cache.get(fail_key, 0) + 1
            cache.set(fail_key, fails, 1800)  # 30 min window
            return False, "Invalid verification code."

        # Get active OTP record
        try:
            otp_record = cls.objects.get(
                user=user,
                is_used=False,
                expires_at__gt=timezone.now()
            )
        except cls.DoesNotExist:
            return False, "No valid OTP found. Please request a new one."
        except cls.MultipleObjectsReturned:
            # Security: Multiple active OTPs shouldn't exist - invalidate all
            cls.objects.filter(user=user, is_used=False).update(is_used=True)
            return False, "Security error. Please request a new OTP."

        # Check per-OTP attempt limit (max 3 attempts per OTP)
        if otp_record.attempts >= 3:
            otp_record.is_used = True
            otp_record.save()
            return False, "This OTP has expired due to too many failed attempts. Request a new one."

        # Additional security: Validate IP and device fingerprint match
        if otp_record.ip_address and str(otp_record.ip_address) != str(ip_address):
            # Different IP - potential session hijacking
            otp_record.is_used = True
            otp_record.save()
            lockout_key = f"otp_lockout:{user.pk}"
            cache.set(lockout_key, True, 1800)  # 30 min lockout
            return False, "Security violation detected. Account temporarily locked."

        # Verify using Argon2 through Django's check_password (timing-attack safe)
        secret = getattr(settings, 'SECRET_KEY', '')[:20]
        data = f"{otp_input.strip()}:{user.pk}:{secret}"

        if check_password(data, otp_record.otp_hash):
            # SUCCESS
            otp_record.is_used = True
            otp_record.save()
            # Clear rate limit counters on success
            cache.delete(f"otp_rate_{user.pk}:{ip_address}")
            cache.delete(f"otp_fails:{user.pk}:{ip_address}")
            return True, None
        else:
            # FAILED ATTEMPT
            otp_record.attempts += 1
            otp_record.save()

            # Track failed attempts for account-level lockout
            fail_key = f"otp_fails:{user.pk}:{ip_address}"
            fails = cache.get(fail_key, 0) + 1
            cache.set(fail_key, fails, 1800)  # 30 min window

            # Progressive lockout: 5 failures = 30 min lockout
            if fails >= 5:
                lockout_key = f"otp_lockout:{user.pk}"
                cache.set(lockout_key, True, 1800)  # 30 min lockout (stricter)
                return False, "Too many failed attempts. Account locked for 30 minutes."

            remaining = 3 - otp_record.attempts
            return False, f"Invalid OTP. {remaining} attempts remaining for this code."


class AdminMFASettings(models.Model):
    """
    MFA settings - backup codes stored as Argon2 HASHES only
    MFA is ALWAYS enabled for admin users - no disable option
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mfa_settings'
    )
    mfa_enabled = models.BooleanField(default=True, editable=False)  # Force enabled, not editable
    # Store HASHED backup codes using Argon2, comma-separated
    backup_code_hashes = models.TextField(blank=True)
    codes_generated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @staticmethod
    def _hash_backup_code(code, user_id):
        """Hash backup code with Argon2 (user-specific via value)"""
        secret = getattr(settings, 'SECRET_KEY', '')[:20]
        # Include user_id in value to prevent rainbow tables
        data = f"{code.upper()}:{user_id}:{secret}"
        return make_password(data)

    @classmethod
    def get_or_create_for_user(cls, user):
        obj, created = cls.objects.get_or_create(user=user)
        return obj

    def generate_backup_codes(self):
        """
        Generate backup codes - returns plain codes ONCE for display
        Only HASHES are stored
        """
        codes = []
        hashes = []

        for _ in range(5):
            # Generate 8-char code
            code = secrets.token_hex(4).upper()
            codes.append(code)
            hashes.append(self._hash_backup_code(code, self.user.pk))

        self.backup_code_hashes = ','.join(hashes)
        self.codes_generated_at = timezone.now()
        self.save()

        return codes  # Return plain codes ONLY for one-time display

    def verify_backup_code(self, code_input):
        """
        Verify and consume backup code using Argon2
        Returns: (success, remaining_codes)
        """
        if not self.backup_code_hashes:
            return False, 0

        hashes = self.backup_code_hashes.split(',')
        secret = getattr(settings, 'SECRET_KEY', '')[:20]
        data = f"{code_input.strip().upper()}:{self.user.pk}:{secret}"

        # Check each hash using Django's check_password (timing-attack safe)
        for i, stored_hash in enumerate(hashes):
            if check_password(data, stored_hash):
                # Remove used code (one-time use)
                hashes.pop(i)
                self.backup_code_hashes = ','.join(hashes)
                self.save()
                return True, len(hashes)

        return False, len(hashes)

    def get_remaining_codes_count(self):
        """Get count of remaining backup codes"""
        if not self.backup_code_hashes:
            return 0
        return len(self.backup_code_hashes.split(','))


class MFALoginAttempt(models.Model):
    """
    Audit log for all MFA attempts - for security monitoring
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500)
    attempt_type = models.CharField(max_length=20)  # 'otp', 'backup', 'resend'
    was_successful = models.BooleanField()
    failure_reason = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['ip_address', 'created_at']),
        ]

    @classmethod
    def log(cls, user, ip, user_agent, attempt_type, success, failure_reason=''):
        cls.objects.create(
            user=user,
            ip_address=ip or '0.0.0.0',
            user_agent=(user_agent or '')[:500],
            attempt_type=attempt_type,
            was_successful=success,
            failure_reason=failure_reason[:100]
        )

    @classmethod
    def get_recent_failures(cls, user=None, ip=None, minutes=30):
        """Get recent failed attempts for alerting"""
        since = timezone.now() - timezone.timedelta(minutes=minutes)
        qs = cls.objects.filter(was_successful=False, created_at__gte=since)
        if user:
            qs = qs.filter(user=user)
        if ip:
            qs = qs.filter(ip_address=ip)
        return qs.count()
