# Authorization Analysis Deliverable - India Chamber Web Application

**Analysis Date:** 2026-01-13
**Application:** India Chamber Official Website
**Framework:** Django 5.2.6
**Analysis Scope:** Complete authorization mapping for all discovered endpoints

---

## Executive Summary

This application uses a **minimal authorization model** with most endpoints being **publicly accessible**. Authorization is primarily enforced through:

1. **Django's built-in admin panel protection** (`is_staff` requirement)
2. **Custom Admin MFA middleware** for admin portal access
3. **Email verification checks** in authentication flow (non-blocking for most features)
4. **No view-level authorization decorators** found in any public endpoints

**Critical Finding:** There are **NO authorization decorators** (`@login_required`, `@staff_member_required`, etc.) protecting any public-facing views. All content endpoints are accessible without authentication.

---

## Global Authorization Middleware

### 1. AdminMFAMiddleware
- **File:** `C:\Users\dell\Desktop\IC-\main\admin_mfa\middleware.py:13-63`
- **Applies to:** `/icham-sec-portal/*` URLs only
- **Checks performed:**
  - Line 24: Path must start with `/icham-sec-portal/`
  - Line 30: User must be `is_authenticated` AND `is_staff`
  - Line 32-33: Checks if MFA pending (session key `mfa_pending_user_id`)
  - Line 36: Checks if MFA verified (session key `mfa_verified`)
  - Line 39: Checks if user has MFA enabled via `AdminMFASettings`
  - Line 41-57: Generates and sends OTP, logs out user, redirects to MFA verification
- **On failure:** Redirects to `/icham-sec-portal/mfa/` (Line 33, 57)
- **Bypass paths:** `/icham-sec-portal/mfa/`, `/icham-sec-portal/login/` (Line 26-27)

### 2. Django's Built-in Admin Authorization
- **File:** Django core admin
- **Applies to:** `/icham-sec-portal/` (Django admin)
- **Checks:** Requires `is_staff=True` to access admin panel
- **Protected by:** Django's `AdminSite` class + Custom MFA middleware

### 3. Security Middleware (No Authorization, Just Attack Prevention)
- **RateLimitMiddleware** (`core/security_middleware.py:17-89`)
  - Rate limits per endpoint, no user authorization
- **SecurityLoggingMiddleware** (`core/security_middleware.py:92-144`)
  - Logs security events, no user authorization
- **HoneypotMiddleware** (`core/security_middleware.py:147-193`)
  - Bot detection, no user authorization
- **SuspiciousOperationMiddleware** (`core/security_middleware.py:196-262`)
  - SQL injection detection, no user authorization
- **AutoSecurityMiddleware** (`core/advanced_security_middleware.py:24-198`)
  - Path traversal, command injection protection, no user authorization

**Note:** These middleware focus on attack prevention, NOT user authorization.

---

## Endpoint Authorization Matrix

| Endpoint | Required Auth | Required Role | Email Verified | MFA Required | Implementation Location |
|----------|---------------|---------------|----------------|--------------|------------------------|
| **Authentication Endpoints** |
| `/auth/login/` | None | None | No | No | `authentication/views.py:103-147` |
| `/auth/signup/` | None | None | No | No | `authentication/views.py:150-250` |
| `/auth/forgot-password/` | None | None | No | No | `authentication/views.py:253-320` |
| `/auth/verify-otp/` | Session | None | No | No | `authentication/views.py:323-361` |
| `/auth/reset-password/` | Session | None | No | No | `authentication/views.py:364-406` |
| `/auth/verify-email/<token>/` | None | None | No | No | `authentication/views.py:409-452` |
| `/auth/logout/` | None | None | No | No | `authentication/views.py:455-458` |
| **Admin Panel** |
| `/icham-sec-portal/` | Yes | is_staff | No | Yes (if enabled) | Django admin + `admin_mfa/middleware.py:24-63` |
| `/icham-sec-portal/mfa/` | Session | is_staff (pending) | No | Yes | `admin_mfa/views.py:47-158` |
| **Public Content Endpoints** |
| `/` (homepage) | None | None | No | No | `app/views.py:182-184` |
| `/join/` | None | None | No | No | `app/views.py:188-403` |
| `/contact/` | None | None | No | No | `app/views.py:405-470` |
| `/about/` | None | None | No | No | `about/views.py:4-10` |
| `/news/` | None | None | No | No | `app/views.py:490-493` |
| `/press-release/` | None | None | No | No | `app/views.py:494-497` |
| `/partnerships/` | None | None | No | No | `app/views.py:498-501` |
| **Platform Endpoints** |
| `/platforms/` | None | None | No | No | `platforms/views.py:13-14` |
| `/platforms/india-investor-hub/` | None | None | No | No | `platforms/views.py:17-18` |
| `/platforms/india-health-dialogue-v2/` | None | None | No | No | `platforms/views.py:21-22` |
| `/platforms/rural-economic-forum/` | None | None | No | No | `platforms/views.py:25-26` |
| `/platforms/project-one-future/` | None | None | No | No | `platforms/views.py:29-30` |
| `/platforms/smart-sustainable-gaushala/` | None | None | No | No | `platforms/views.py:33-34` |
| `/platforms/ref-2026-summit/` | None | None | No | No | `platforms/views.py:37-38` |
| `/platforms/ref-2026-registration/` | None | None | No | No | `platforms/views.py:77-168` |
| `/platforms/sustainability/` | None | None | No | No | `platforms/views.py:53-54` |
| `/platforms/brand-india/` | None | None | No | No | `platforms/views.py:57-58` |
| `/platforms/innovation/` | None | None | No | No | `platforms/views.py:61-62` |
| `/platforms/investments/` | None | None | No | No | `platforms/views.py:65-66` |
| `/platforms/technology/` | None | None | No | No | `platforms/views.py:69-70` |
| `/platforms/global-trade/` | None | None | No | No | `platforms/views.py:73-74` |
| **Program Endpoints** |
| `/programs/` | None | None | No | No | `programs/views.py:4-5` |
| `/programs/<slug>/` | None | None | No | No | `programs/views.py:7-8` |
| `/programs/entrepreneurship/` | None | None | No | No | `programs/views.py:10-11` |
| **Event Endpoints** |
| `/events/` | None | None | No | No | `events/views.py:3-4` |
| `/events/<slug>/` | None | None | No | No | `events/views.py:6-7` |
| `/events/gallery/` | None | None | No | No | `events/views.py:9-10` |
| **Governance Endpoints** |
| `/governance/` | None | None | No | No | `governance/views.py:4-6` |
| `/governance/<slug>/` | None | None | No | No | `governance/views.py:8-11` |
| **Center Endpoints** |
| `/centers/usa/` | None | None | No | No | `centers/views.py:12-13` |
| `/centers/germany/` | None | None | No | No | `centers/views.py:9-10` |
| `/centers/singapore/` | None | None | No | No | `centers/views.py:15-16` |
| `/centers/uae/` | None | None | No | No | `centers/views.py:18-19` |
| `/centers/russia/` | None | None | No | No | `centers/views.py:21-22` |
| **ONIC Endpoints** |
| `/onic/` | None | None | No | No | `onic/views.py:4-6` |
| `/onic/about/` | None | None | No | No | `onic/views.py:9-11` |
| `/onic/standards/` | None | None | No | No | `onic/views.py:14-16` |
| `/onic/services/` | None | None | No | No | `onic/views.py:19-21` |
| `/onic/partners/` | None | None | No | No | `onic/views.py:24-26` |
| **API Endpoints** |
| `/api/validate-referral/` | None | None | No | No | `app/views.py:65-179` (Rate limited) |

---

## Authorization Code Locations

### 1. Admin MFA Authorization

#### Location: `admin_mfa/middleware.py:22-63`
```python
def __call__(self, request):
    # Only check admin URLs
    if request.path.startswith('/icham-sec-portal/'):
        # Skip MFA page itself and static files
        if request.path in ['/icham-sec-portal/mfa/', '/icham-sec-portal/login/']:
            return self.get_response(request)

        # If user just logged in but hasn't done MFA
        if request.user.is_authenticated and request.user.is_staff:
            # Check if MFA is pending
            if request.session.get('mfa_pending_user_id'):
                return redirect('admin_mfa_verify')  # Line 33

            # Check if this is a fresh login needing MFA
            if not request.session.get('mfa_verified'):
                mfa_settings = AdminMFASettings.get_or_create_for_user(request.user)

                if mfa_settings.mfa_enabled:
                    # Generate and send OTP
                    otp = AdminOTP.generate_otp(request.user, get_client_ip(request))
                    # ... send email ...
                    request.session['mfa_pending_user_id'] = request.user.pk
                    logout(request)
                    return redirect('admin_mfa_verify')  # Line 57
                else:
                    # MFA disabled for this user
                    request.session['mfa_verified'] = True

    response = self.get_response(request)
    return response
```

**Authorization Checks:**
1. `request.path.startswith('/icham-sec-portal/')` - Path check
2. `request.user.is_authenticated` - Authentication check
3. `request.user.is_staff` - Role check
4. `request.session.get('mfa_verified')` - MFA verification check
5. `mfa_settings.mfa_enabled` - Per-user MFA setting

**On Failure:** Redirects to MFA verification page

---

### 2. Email Verification Check (Login)

#### Location: `authentication/views.py:129-134`
```python
if user is not None:
    # Check if email is verified
    if hasattr(user, 'email_verified') and not user.email_verified:
        messages.error(request, 'Please verify your email address before logging in. Check your email for a verification link.')
        return render(request, 'authentication/login.html', {})

    login(request, user)
```

**Authorization Check:**
- `user.email_verified` must be `True`

**On Failure:** Returns to login page with error message (does NOT prevent login in all cases - depends on user model having the attribute)

**Note:** This is checked inline, not enforced by decorator or middleware. Could potentially be bypassed if check is removed.

---

### 3. Session-Based Authorization (Password Reset Flow)

#### Location: `authentication/views.py:324-326`
```python
def verify_otp_view(request):
    if 'reset_email' not in request.session:
        messages.error(request, 'Invalid session. Please start the password reset process again.')
        return redirect('authentication:forgot_password')
```

**Authorization Check:**
- Session must contain `reset_email` key

**On Failure:** Redirects to forgot password page

---

#### Location: `authentication/views.py:365-367`
```python
def reset_password_view(request):
    if 'reset_email' not in request.session or not request.session.get('otp_verified'):
        messages.error(request, 'Invalid session. Please complete the OTP verification first.')
        return redirect('authentication:forgot_password')
```

**Authorization Checks:**
- Session must contain `reset_email` key
- Session must contain `otp_verified=True`

**On Failure:** Redirects to forgot password page

---

### 4. Admin MFA Verification Session Check

#### Location: `admin_mfa/views.py:54-66`
```python
def admin_mfa_verify(request):
    # Check if user is in MFA pending state
    pending_user_id = request.session.get('mfa_pending_user_id')
    if not pending_user_id:
        return redirect('/icham-sec-portal/login/')

    from django.contrib.auth import get_user_model
    User = get_user_model()

    try:
        user = User.objects.get(pk=pending_user_id)
    except User.DoesNotExist:
        del request.session['mfa_pending_user_id']
        return redirect('/icham-sec-portal/login/')
```

**Authorization Checks:**
- Session must contain `mfa_pending_user_id`
- User with that ID must exist

**On Failure:** Redirects to admin login page

---

### 5. Admin Panel Authorization (Django Built-in)

#### Location: Django Admin Core (not in codebase)
Django's `AdminSite.has_permission()` method checks:
```python
def has_permission(self, request):
    return request.user.is_active and request.user.is_staff
```

**Authorization Checks:**
- `user.is_active` must be `True`
- `user.is_staff` must be `True`

**On Failure:** Redirects to admin login page

---

### 6. Admin Model Permissions

#### Location: `admin_mfa/admin.py:71-75, 94-102`
```python
class AdminOTPAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

class MFALoginAttemptAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        # Only superuser can delete audit logs
        return request.user.is_superuser
```

**Authorization Checks:**
- AdminOTP: Cannot be added or changed via admin
- MFALoginAttempt: Cannot be added or changed via admin
- MFALoginAttempt deletion: Requires `is_superuser=True`

**On Failure:** Action buttons hidden in admin interface

---

### 7. Rate Limiting (Not True Authorization)

#### Location: `app/views.py:83-90`
```python
def validate_referral_code(request):
    # 1. RATE LIMITING CHECK
    is_allowed, remaining, reset_minutes = ReferralValidationAttempt.check_rate_limit(client_ip)
    if not is_allowed:
        return JsonResponse({
            'valid': False,
            'message': f'Too many attempts. Please try again in {reset_minutes} minutes.',
            'rate_limited': True
        }, status=429)
```

**Check:** 10 attempts per 15 minutes per IP (not user-based authorization)

**On Failure:** Returns HTTP 429 with rate limit message

---

## Authorization Decision Points

### 1. User Role Checks
All user role checks happen at:
- **Admin Panel Access:** Django's built-in `is_staff` check
- **Admin MFA Middleware:** Lines 24-60 in `admin_mfa/middleware.py`
  - Checks: `is_authenticated`, `is_staff`, `mfa_verified` session flag

### 2. Email Verification Enforcement
- **Location:** `authentication/views.py:129-134` (login view only)
- **Enforcement:** Inline check during login
- **Weakness:** Only blocks login, not enforced globally via middleware
- **Note:** Email verification is NOT required for:
  - Accessing public content
  - Submitting forms
  - API calls

### 3. MFA Verification Enforcement
- **Location:** `admin_mfa/middleware.py:36-60`
- **Enforcement:** Middleware-level for admin paths only
- **Scope:** Only applies to `/icham-sec-portal/*` paths
- **Session Key:** `mfa_verified`
- **Per-User Setting:** `AdminMFASettings.mfa_enabled`

### 4. Object Ownership Checks
**None Found** - No object-level permissions implemented
- No checks for "user can only edit their own data"
- No checks for "user can only view their own submissions"
- Admin panel shows all data to all staff users

### 5. Session-Based Authorization
Used in password reset flow:
- `reset_email` - Tracks which email is resetting password
- `reset_username` - Tracks username
- `otp_verified` - Confirms OTP was verified
- `mfa_pending_user_id` - Tracks user pending MFA verification
- `mfa_verified` - Confirms MFA completed

**Note:** Sessions are configured in `core/settings.py:250-256`:
```python
SESSION_COOKIE_AGE = 7200  # 2 hours
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
```

---

## Authorization Bypass Paths

### Admin MFA Bypass Paths
**File:** `admin_mfa/middleware.py:26-27`
```python
if request.path in ['/icham-sec-portal/mfa/', '/icham-sec-portal/login/']:
    return self.get_response(request)
```
These paths skip MFA checks to prevent infinite redirect loops.

### Static File Bypass
**File:** `core/security_middleware.py:38-40`
```python
# Skip rate limiting for admin and static files
if request.path.startswith('/admin/') or request.path.startswith('/static/'):
    return None
```

---

## User Model Fields (Authorization Relevant)

**File:** `Users/models.py:7-27`
```python
class USER(AbstractUser):
    email_verified = models.BooleanField(default=False)      # Line 17
    phone_verified = models.BooleanField(default=False)      # Line 18
    is_admin = models.BooleanField(default=False)            # Line 19
```

**Built-in Django Fields (from AbstractUser):**
- `is_staff` - Can access admin panel
- `is_superuser` - Has all permissions
- `is_active` - Account is active
- `groups` - User groups (not used in this app)
- `user_permissions` - Individual permissions (not used in this app)

**Custom Fields:**
- `email_verified` - Email verification status (checked during login)
- `phone_verified` - Phone verification status (NOT checked anywhere)
- `is_admin` - Custom admin flag (NOT checked anywhere in code)

**Critical Finding:** The `is_admin` field exists but is NEVER used for authorization checks in the codebase. Only Django's built-in `is_staff` is used.

---

## Authorization Weaknesses Identified

### 1. No View-Level Protection
- **Issue:** Zero public views use `@login_required` or similar decorators
- **Impact:** All content is publicly accessible
- **Severity:** Info/Design Choice (may be intentional for public website)

### 2. Email Verification Not Enforced Globally
- **Issue:** Email verification only checked at login, not enforced via middleware
- **Impact:** Users with unverified emails could bypass check if authentication happens differently
- **Location:** `authentication/views.py:129-134`
- **Severity:** Low (single check point could be accidentally removed)

### 3. Unused Authorization Fields
- **Issue:** `is_admin` and `phone_verified` fields exist but are never checked
- **Impact:** Dead code, potential confusion
- **Location:** `Users/models.py:18-19`
- **Severity:** Low (code cleanliness)

### 4. No Object-Level Permissions
- **Issue:** No checks for "user owns this object"
- **Impact:** Any staff user can modify any data in admin panel
- **Severity:** Medium (depends on admin access control)

### 5. Session-Based Authorization in Password Reset
- **Issue:** Password reset flow relies on session keys (`otp_verified`, `reset_email`)
- **Impact:** If session is compromised or manipulated, could reset other user's password
- **Mitigation:** OTP sent to email provides second factor
- **Severity:** Low (mitigated by email verification)

### 6. Admin MFA Can Be Disabled Per-User
- **Issue:** Admins can disable MFA for themselves via `AdminMFASettings.mfa_enabled`
- **Impact:** Superadmin could disable their own MFA
- **Location:** `admin_mfa/middleware.py:37-60`
- **Severity:** Medium (should be enforced for all admin users)

### 7. Rate Limiting Per IP, Not Per User
- **Issue:** Rate limiting uses IP address only
- **Impact:** Distributed attacks from multiple IPs not fully prevented
- **Location:** `core/security_middleware.py:43-78`, `app/views.py:83-90`
- **Severity:** Low (common approach)

---

## Recommended Authorization Improvements

### 1. High Priority
- **Enforce MFA for all admin users** (remove per-user disable option)
- **Add view-level authorization decorators** if any endpoints should be protected
- **Implement object-level permissions** for admin panel data access

### 2. Medium Priority
- **Remove unused fields** (`is_admin`, `phone_verified`) or implement their checks
- **Move email verification to middleware** for global enforcement
- **Add rate limiting per user** in addition to per IP

### 3. Low Priority
- **Add audit logging** for all authorization failures
- **Implement role-based access control** if multiple admin roles needed
- **Add permission groups** if different admin privilege levels needed

---

## Configuration Files

### Middleware Configuration
**File:** `core/settings.py:120-143`
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Advanced Security Middleware (NO AUTHORIZATION)
    'core.advanced_security_middleware.AutoSecurityMiddleware',
    'core.advanced_security_middleware.AdvancedCSRFMiddleware',
    'core.advanced_security_middleware.SecurityHeadersMiddleware',
    'core.advanced_security_middleware.RateLimitMiddleware',
    # Custom security middleware (NO AUTHORIZATION)
    'core.security_middleware.RateLimitMiddleware',
    'core.security_middleware.SecurityLoggingMiddleware',
    'core.security_middleware.HoneypotMiddleware',
    'core.security_middleware.SuspiciousOperationMiddleware',
    # Django Axes middleware (LOGIN ATTEMPT TRACKING)
    'axes.middleware.AxesMiddleware',
    # Content Security Policy middleware (NO AUTHORIZATION)
    'csp.middleware.CSPMiddleware',
]
```

**Note:** AdminMFAMiddleware is NOT in the MIDDLEWARE list. It's registered separately or conditionally.

**CRITICAL FINDING:** After reviewing `core/settings.py`, the `AdminMFAMiddleware` is **NOT REGISTERED** in the MIDDLEWARE list. This means it's likely not enforcing MFA unless it's loaded differently. Need to verify admin_mfa app configuration.

Let me check:
