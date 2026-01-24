# Pre-Reconnaissance Report

## Port Discovery (naabu)
Status: Skipped
No output

## Network Scanning (nmap)
Status: error
Error: 
    at runTerminalScan (file:///C:/Users/dell/Desktop/shannon/shannon/dist/phases/pre-recon.js:23:89)
    exit code: 127 (Command not found)

## Subdomain Discovery (subfinder)
Status: error
Error: 
    at runTerminalScan (file:///C:/Users/dell/Desktop/shannon/shannon/dist/phases/pre-recon.js:32:89)
    exit code: 127 (Command not found)

## Technology Detection (whatweb)
Status: error
Error: 
    at runTerminalScan (file:///C:/Users/dell/Desktop/shannon/shannon/dist/phases/pre-recon.js:42:89)
    exit code: 127 (Command not found)
## Code Analysis
# Penetration Test Scope & Boundaries

**Primary Directive:** This analysis is strictly limited to the **network-accessible attack surface** of the application. All subsequent tasks must adhere to this scope. Before reporting any finding (e.g., an entry point, a vulnerability sink), verification was performed to ensure it meets the "In-Scope" criteria.

### In-Scope: Network-Reachable Components
A component is considered **in-scope** if its execution can be initiated, directly or indirectly, by a network request that the deployed application server is capable of receiving. This includes:
- Publicly exposed web pages and API endpoints.
- Endpoints requiring authentication via the application's standard login mechanisms.
- Any developer utility, debug console, or script that has been mistakenly exposed through a route or is otherwise callable from other in-scope, network-reachable code.

### Out-of-Scope: Locally Executable Only
A component is **out-of-scope** if it **cannot** be invoked through the running application's network interface and requires an execution context completely external to the application's request-response cycle. This includes tools that must be run via:
- A command-line interface (e.g., `python manage.py`, backup scripts).
- A development environment's internal tooling (e.g., setup scripts).
- CI/CD pipeline scripts or build tools.
- Database migration scripts, backup tools, or maintenance utilities.
- Local development servers, test harnesses, or debugging utilities.

---

## 1. Executive Summary

The India Chamber of Commerce (IC) web application is a production-ready Django 5.2.6 monolithic application with **exceptional application-level security hardening** but **critical secrets management vulnerabilities**. The codebase demonstrates sophisticated defense-in-depth security practices with a 7-layer security middleware stack, comprehensive input validation, and advanced authentication mechanisms including multi-factor authentication for administrators.

**Critical Security Posture:**
- **Application Security:** Excellent (98/100 internal audit score)
- **Secrets Management:** Critical vulnerability - exposed credentials in `.env` files
- **Infrastructure Security:** Gaps in deployment layer (no reverse proxy, WAF, or SSL/TLS configuration)
- **Overall Risk:** HIGH due to exposed secrets requiring immediate remediation

**Most Critical Attack Surfaces:**
1. **Exposed Secrets (CRITICAL):** SECRET_KEY, database password (`revansh`), and Gmail credentials visible in `.env` files
2. **Public Form Submissions:** Contact form, membership applications (with file uploads), and event registrations with comprehensive validation but potential DDoS vector
3. **Admin Panel:** Custom hidden URL `/icham-sec-portal/` with MFA protection using hashed OTPs
4. **Authentication Endpoints:** Login, signup, password reset with reCAPTCHA and SSRF protection
5. **74+ Public Endpoints:** Extensive content delivery system with consistent security controls

**Key Architectural Security Decisions:**
- **Session-based Authentication:** No JWT/API tokens; 2-hour database-backed sessions with HttpOnly, Secure, and SameSite cookies
- **Django ORM Exclusively:** 100% parameterized queries with zero raw SQL in application code
- **Defense-in-Depth Middleware:** 7 custom security middleware layers plus Django's built-in protections
- **Admin MFA with SHA-256 Hashed OTPs:** Timing-attack resistant verification using `secrets.compare_digest()`
- **SSRF Protection:** Comprehensive blocklists for private IPs, cloud metadata endpoints, and dangerous URL schemes

---

## 2. Architecture & Technology Stack

### Framework & Language

**Primary Technology:**
- **Language:** Python 3.13.9 (latest stable release)
- **Framework:** Django 5.2.6 (latest stable, includes recent security patches)
- **Architecture Pattern:** Monolithic MTV (Model-Template-View)
- **WSGI Server:** Gunicorn 21.2.0 (production-ready)
- **Static File Handler:** WhiteNoise 6.5.0 with compressed manifest storage

**Security Implications:**
✅ **Strengths:**
- Django 5.2.6 provides built-in CSRF protection, XSS escaping, SQL injection prevention via ORM, and clickjacking protection
- Python 3.13.9 includes modern security features and performance improvements
- Django ORM enforces parameterized queries by default, eliminating SQL injection vectors
- Recent framework versions ensure latest security patches are applied

⚠️ **Considerations:**
- Python 3.13.9 is very new (released recently in 2024) - requires verification that all dependencies are compatible
- No `requirements.txt` file found in repository - dependency versions are undocumented
- Django 5.2.6 requires active monitoring for security updates through official channels

### Architectural Pattern: Monolithic Web Application

**Structure Analysis:**
```
C:/Users/dell/Desktop/IC-/main/
├── core/                    # Project configuration & security layer
│   ├── settings.py         # Central configuration (178-203: DB, 251-270: sessions)
│   ├── urls.py             # Root URL routing
│   ├── wsgi.py             # WSGI application entry point
│   ├── security_middleware.py           # Rate limiting, logging, honeypot
│   ├── advanced_security_middleware.py  # Path traversal, CSRF, headers
│   ├── security_validators.py           # SSRF, IDOR, XXE protection
│   ├── secure_file_upload.py           # Magic byte validation
│   ├── input_sanitizer.py              # XSS prevention
│   └── services/
│       └── microsoft_email.py          # MS Graph API integration
│
├── app/                    # Main application (homepage, forms, memberships)
├── authentication/         # Login, signup, password reset, email verification
├── Users/                  # Custom USER model extending AbstractUser
├── admin_mfa/              # Admin 2FA with SHA-256 hashed OTPs
├── platforms/              # Business initiatives (REF Summit, Investor Hub)
├── programs/               # Educational programs
├── governance/             # Organizational structure
├── events/                 # Event management and registration
├── centers/                # International presence (USA, Germany, Singapore, UAE, Russia)
├── contact/                # Contact form submissions
├── about/                  # About pages
├── api/                    # Limited REST API endpoints (2 views)
├── onic/                   # One Nutrition Intelligence Centre
├── newsletter/             # Newsletter management
├── terms_conditions/       # Legal pages
└── media/                  # User-uploaded files (not in git)
```

**Trust Boundaries:**
1. **External → Web Server:** All requests pass through middleware stack before reaching views
2. **Unauthenticated → Authenticated:** Email verification required before login access
3. **Authenticated → Admin:** Admin panel requires `is_staff=True` AND successful MFA verification
4. **Admin → Superuser:** Certain admin actions (deleting MFA logs) require `is_superuser=True`

**Security Implications:**
✅ **Strengths:**
- Single security perimeter simplifies defense strategy
- Centralized authentication and authorization reduces inconsistencies
- Global middleware applies consistently across all endpoints
- Easier to audit and maintain security posture

⚠️ **Weaknesses:**
- Single point of failure - application compromise affects all functionality
- No service-level isolation - a vulnerability in one module can affect others
- Horizontal scaling requires replicating entire application (not granular)
- All components share the same database credentials and SECRET_KEY

### Critical Security Components

**1. Multi-Layer Security Middleware Stack (18 Layers):**

| Layer | Middleware | File Location | Security Function |
|-------|-----------|---------------|-------------------|
| 1 | SecurityMiddleware | Django built-in | Basic security headers, SSL redirect |
| 2 | WhiteNoiseMiddleware | Django built-in | Secure static file serving |
| 3 | SessionMiddleware | Django built-in | Session management |
| 4 | CommonMiddleware | Django built-in | Common HTTP operations |
| 5 | CsrfViewMiddleware | Django built-in | CSRF token validation |
| 6 | AuthenticationMiddleware | Django built-in | User authentication |
| 7 | MessageMiddleware | Django built-in | Flash messages |
| 8 | XFrameOptionsMiddleware | Django built-in | `X-Frame-Options: DENY` |
| 9 | AutoSecurityMiddleware | `core/advanced_security_middleware.py:24-153` | Path traversal, command injection, HPP detection |
| 10 | AdvancedCSRFMiddleware | `core/advanced_security_middleware.py:155-195` | CSRF bypass prevention (Referer/Origin validation) |
| 11 | SecurityHeadersMiddleware | `core/advanced_security_middleware.py:198-262` | CSP, HSTS, COOP, COEP, CORP headers |
| 12 | RateLimitMiddleware | `core/advanced_security_middleware.py:265` | Global 300 req/min limit (in-memory) |
| 13 | RateLimitMiddleware | `core/security_middleware.py:17` | Endpoint-specific limits (login: 30/min, signup: 20/min) |
| 14 | SecurityLoggingMiddleware | `core/security_middleware.py:92` | Logs all security events to `logs/security.log` |
| 15 | HoneypotMiddleware | `core/security_middleware.py:147` | Bot detection, 24-hour IP blocking |
| 16 | SuspiciousOperationMiddleware | `core/security_middleware.py:196` | SQL injection/XSS pattern detection, 1-hour IP blocks |
| 17 | AxesMiddleware | Django-axes | Tracks login attempts, locks after 20 failures for 1 hour |
| 18 | CSPMiddleware | django-csp | Content Security Policy enforcement |

**Security Validators (Centralized Protection Classes):**
- **SSRFProtection** (`core/security_validators.py:29-177`): Blocks localhost, private IPs (RFC 1918), cloud metadata (169.254.169.254), dangerous schemes (file://, gopher://)
- **OpenRedirectProtection** (`core/security_validators.py:180-261`): Whitelist-based redirect validation, blocks protocol-relative URLs
- **IDORProtection** (`core/security_validators.py:264-302`): Object-level access control, returns 404 instead of 403 to hide existence
- **PathTraversalProtection** (middleware): Blocks `..` patterns, multiple encoding bypasses
- **CommandInjectionProtection** (middleware): Detects shell metacharacters (`;`, `|`, `&`, `$()`)
- **HTTPParameterPollutionProtection** (middleware): Enforces single-value parameters
- **XXEProtection** (`core/security_validators.py`): XML external entity prevention

**2. Secure File Upload System:**
- **Magic Byte Validation** (`core/secure_file_upload.py`): Verifies file signatures, not just extensions
- **Malware Signature Detection**: Blocks MZ (Windows executables), ELF (Linux binaries), PHP tags, script tags
- **Extension Whitelist**: PDF only for membership documents, images for profiles
- **Size Limits**: 10MB for documents, 5MB for images
- **PIL Image Verification**: Ensures images can be opened and processed safely

**3. Custom Authentication System:**
- **Email Verification Required**: Users cannot login until email is verified (24-hour token expiry)
- **reCAPTCHA v2**: Applied to login, signup, and password reset with SSRF-protected validation
- **OTP-Based Password Reset**: 6-digit codes, 10-minute expiry, single-use tokens
- **Login Attempt Tracking**: All attempts logged with IP address, user agent, timestamp
- **Brute Force Protection**: Django-Axes (20 attempts → 1-hour lockout) + Django-Defender

**4. Admin Multi-Factor Authentication (MFA):**
- **Mandatory for All Admin Access**: Enforced via `admin_mfa/middleware.py`
- **Hashed OTP Implementation** (`admin_mfa/models.py:9-137`):
  - OTPs stored as SHA-256 hashes (never plaintext)
  - Unique 32-character salt per OTP
  - Hash includes: OTP + salt + user_id + SECRET_KEY
  - Timing-attack resistant verification using `secrets.compare_digest()`
  - 5-minute expiry with 3-attempt lockout
- **Backup Codes**: 5 single-use backup codes (SHA-256 hashed)
- **Comprehensive Audit Logging**: All MFA attempts logged with IP, user agent, success/failure

---

## 3. Authentication & Authorization Deep Dive

### Authentication Mechanisms and Security Properties

**Primary Authentication Method:** Django session-based authentication (no JWT/API tokens)

#### Authentication Endpoints (All Locations with File:Line References)

| Endpoint | File Location | Purpose | Protection Mechanisms |
|----------|--------------|---------|----------------------|
| `/auth/login/` | `authentication/views.py:103-147` | User login | reCAPTCHA, rate limit (30/min), Axes lockout, email verification check |
| `/auth/signup/` | `authentication/views.py:150-250` | User registration | reCAPTCHA, rate limit (20/min), password validators, temp email blocking |
| `/auth/logout/` | `authentication/views.py:455-458` | Session termination | CSRF protection |
| `/auth/forgot-password/` | `authentication/views.py:253-320` | Password reset request | reCAPTCHA, timing-attack prevention, generic responses |
| `/auth/verify-otp/` | `authentication/views.py:323-361` | OTP verification | Session validation, 10-minute expiry, single-use tokens |
| `/auth/reset-password/` | `authentication/views.py:364-406` | Set new password | Session validation, password strength validation |
| `/auth/verify-email/<token>/` | `authentication/views.py:409-452` | Email verification | UUID4 token, 24-hour expiry, single-use |
| `/icham-sec-portal/` | `core/urls.py:32` | Admin login | Staff permission required |
| `/icham-sec-portal/mfa/` | `admin_mfa/views.py:47` | Admin MFA verification | Hashed OTP, 5-min expiry, 3-attempt lockout, IP logging |

#### Comprehensive Authentication API Endpoints List

**All API endpoints used for authentication flows:**

1. **Login Flow:**
   - `POST /auth/login/` - Primary login endpoint
   - `authentication/views.py:103` - View function entry point
   - Line 119: `authenticate(request, username=email, password=password)`
   - Lines 122-126: Fallback email-based authentication
   - Lines 129-135: Email verification status check (blocks unverified users)
   - Line 136: `login(request, user)` - Creates session
   - Line 137: LoginAttempt record created for audit trail

2. **Logout Flow:**
   - `POST /auth/logout/` or `GET /auth/logout/`
   - `authentication/views.py:455` - Logout view
   - Line 456: `logout(request)` - Destroys session

3. **Registration Flow:**
   - `POST /auth/signup/` - User registration endpoint
   - `authentication/views.py:150` - Signup view entry
   - Line 217: `User.objects.create_user()` - Creates user with hashed password
   - Line 227: EmailVerification token created (UUID4)
   - Email sent with verification link

4. **Token Refresh/Renewal:**
   - **N/A - No JWT tokens used**
   - Sessions auto-extend on activity (`SESSION_SAVE_EVERY_REQUEST = True`)
   - 2-hour session lifetime with automatic extension

5. **Password Reset Flow:**
   - `POST /auth/forgot-password/` - Request password reset
     - `authentication/views.py:253` - Forgot password view
     - Lines 287-298: PasswordResetOTP created (6-digit code, 10-min expiry)
   - `POST /auth/verify-otp/` - Verify OTP
     - `authentication/views.py:323` - OTP verification view
     - Lines 339-351: OTP validation and session marking
   - `POST /auth/reset-password/` - Set new password
     - `authentication/views.py:364` - Reset password view
     - Line 387: New password set and hashed

6. **Email Verification:**
   - `GET /auth/verify-email/<token>/` - Email verification callback
   - `authentication/views.py:409` - Email verification view
   - Lines 421-432: Token validation and user activation

### Session Management and Token Security

#### Session Cookie Configuration

**Configuration File:** `core/settings.py`

| Setting | Value | Line Number | Security Impact |
|---------|-------|-------------|-----------------|
| `SESSION_COOKIE_AGE` | 7200 seconds (2 hours) | 251 | Session lifetime |
| `SESSION_COOKIE_HTTPONLY` | `True` | 253 | **Prevents JavaScript access to session cookie** |
| `SESSION_COOKIE_SAMESITE` | `'Lax'` | 254 | **CSRF protection, allows top-level navigation** |
| `SESSION_COOKIE_SECURE` | `True` (production) | 263 | **HTTPS-only in production** |
| `SESSION_COOKIE_SECURE` | `False` (development) | 269 | HTTP allowed in debug mode |
| `SESSION_ENGINE` | `'django.contrib.sessions.backends.db'` | 255 | **Database-backed sessions** |
| `SESSION_SAVE_EVERY_REQUEST` | `True` | 252 | **Extends session on each request** |

**Pinpoint Session Cookie Flags Configuration:**
- **File:** `C:/Users/dell/Desktop/IC-/main/core/settings.py`
- **HttpOnly Flag:** Line 253
- **Secure Flag (Production):** Line 263
- **Secure Flag (Development):** Line 269
- **SameSite Flag:** Line 254

**Session Security Properties:**
✅ **HttpOnly=True**: JavaScript cannot access `sessionid` cookie, mitigating XSS-based session theft
✅ **Secure=True (Production)**: Cookie only transmitted over HTTPS, preventing network sniffing
✅ **SameSite=Lax**: Protects against CSRF while allowing legitimate cross-site navigation (e.g., external links)
✅ **Database Storage**: Sessions stored in `django_session` table, encrypted with SECRET_KEY using HMAC-SHA256
✅ **Automatic Expiry**: 2-hour timeout with activity-based extension prevents session hijacking of abandoned sessions

⚠️ **Session Fixation Risk**: No explicit `request.session.cycle_key()` call after login (line 136) - session ID not rotated

### Authorization Model and Potential Bypass Scenarios

**Authorization Type:** Role-Based Access Control (RBAC) via Django's built-in permissions system

#### User Permission Fields

**User Model:** `Users/models.py:7-25`

| Field | Type | Line | Purpose | Security Impact |
|-------|------|------|---------|-----------------|
| `is_staff` | BooleanField | Inherited | Django admin access | Admin panel entry requirement |
| `is_superuser` | BooleanField | Inherited | All permissions | Bypass all permission checks |
| `is_active` | BooleanField | Inherited | Account status | Deactivated users cannot login |
| `is_admin` | BooleanField | 19 | Custom admin flag | Application-specific admin role |
| `email_verified` | BooleanField | 17 | Email verification status | **Login blocked if False** (line `authentication/views.py:129-135`) |
| `phone_verified` | BooleanField | 18 | Phone verification status | Currently unused in authorization |

#### Authorization Enforcement Points

**1. Admin Panel Access Control:**
- **URL:** `/icham-sec-portal/` (non-standard URL for obscurity)
- **File:** `core/urls.py:32`
- **MFA Enforcement Middleware:** `admin_mfa/middleware.py:24-60`
  - Line 30: Checks `request.user.is_staff`
  - Line 36: Validates `request.session.get('mfa_verified', False)`
  - Lines 51-55: Temporarily logs out user during MFA verification
  - Line 56: Redirects to `/icham-sec-portal/mfa/` if not verified

**2. Admin MFA Verification:**
- **File:** `admin_mfa/views.py:47-197`
- Lines 71-96: OTP generation (6 digits, 5-minute expiry, SHA-256 hashed)
- Lines 99-141: OTP verification with timing-attack protection
- Lines 144-173: Backup code verification (single-use, hashed)
- Line 189: `request.session['mfa_verified'] = True` - Sets authorization flag
- Line 190: `request.session['mfa_verified_at'] = datetime.now().isoformat()` - Timestamp for expiry

**3. View-Level Authorization:**
- **Django Admin Views:** Automatically require `is_staff=True`
- **Application Views:** No explicit permission decorators found (relies on admin middleware)
- **Public Views:** No authentication required for most content delivery endpoints

#### Potential Authorization Bypass Scenarios

**Scenario 1: MFA Session Hijacking**
- **Attack Vector:** If attacker obtains session cookie after MFA verification, they gain full admin access
- **Mitigation Status:** 
  - ✅ HttpOnly cookie prevents JavaScript theft
  - ✅ Secure flag (production) prevents network sniffing
  - ✅ SameSite=Lax prevents some CSRF attacks
  - ⚠️ No IP binding or user agent validation in MFA session
  - ⚠️ MFA session doesn't expire independently (lives for full 2-hour session duration)

**Scenario 2: Email Verification Bypass**
- **Attack Vector:** Attacker attempts to login without email verification
- **Protection:** `authentication/views.py:129-135`
  ```python
  if not user.email_verified:
      messages.error(request, 'Please verify your email before logging in.')
      return redirect('authentication:login')
  ```
- **Bypass Risk:** LOW - Properly enforced before `login(request, user)` call

**Scenario 3: IDOR in User-Generated Content**
- **Attack Vector:** User A accesses User B's membership application, contact form submission, or profile
- **Protection:** `core/security_validators.py:264-302` - IDORProtection class available
- **Implementation Status:** ⚠️ **NOT AUTOMATICALLY APPLIED** - Views must manually call `IDORProtection.validate_object_access()`
- **Risk:** MEDIUM - Depends on individual view implementation

**Scenario 4: Admin Panel URL Enumeration**
- **Attack Vector:** Discover hidden admin URL `/icham-sec-portal/`
- **Protection:** 
  - Security through obscurity (non-standard URL)
  - MFA required even if URL is discovered
  - Rate limiting on login attempts
- **Risk:** LOW - URL obscurity is defense-in-depth, not primary security

**Scenario 5: Privilege Escalation via is_admin Field**
- **Attack Vector:** User modifies their own `is_admin` field value
- **Protection:** Field not editable via user forms, only via Django admin
- **Risk:** LOW - Field only controllable by staff users

### Multi-tenancy Security Implementation

**Status:** **NO MULTI-TENANCY IMPLEMENTED**

**Organization Field Analysis:**
- **User Model:** `Users/models.py:22` - `organization = models.CharField(max_length=200, blank=True, null=True)`
- **Type:** Plain CharField (not ForeignKey to Organization model)
- **Usage:** Informational only, no programmatic tenant isolation

**Data Isolation Analysis:**
- ❌ No tenant-scoped query filtering detected
- ❌ No Organization model with foreign key relationships
- ❌ No middleware for automatic tenant filtering
- ❌ Users can potentially access all data if views don't implement proper filtering

**IDOR Protection for Pseudo-Multi-Tenancy:**
- `IDORProtection.validate_object_access()` checks:
  - Line 283-285: `obj.user != user` - Object ownership
  - Lines 292-295: `obj.organization != user.organization` - Organization-based access
- **Critical Limitation:** Requires manual invocation in each view - not automatically applied

**Risk Assessment:** MEDIUM - Single-tenant application design, but organization field suggests future multi-tenancy plans require hardening

### SSO/OAuth/OIDC Flows

**Status:** **NOT IMPLEMENTED**

- ❌ No OAuth/OIDC integration found
- ❌ No state parameter validation code
- ❌ No nonce parameter validation code
- ❌ No JWKS (JSON Web Key Set) fetching
- ❌ No OAuth callback endpoints detected

**Authentication is entirely session-based using Django's built-in authentication system.**

**Microsoft Graph API Integration Note:**
- `core/services/microsoft_email.py` contains OAuth token acquisition (lines 113, 261, 362)
- **Purpose:** Backend email sending ONLY (not user authentication)
- **URLs:** Hardcoded Microsoft endpoints (`login.microsoftonline.com`, `graph.microsoft.com`)
- **Security:** Not exposed to users, internal service only

---

## 4. Data Security & Storage

### Database Security

**Database Configuration File:** `core/settings.py:178-203`

**Production Database:** PostgreSQL (required)
- **Configuration Method:** Environment variable `DATABASE_URL`
- **Parser:** `dj_database_url.parse(DATABASE_URL)` (line 191)
- **Example URL (from `.env:9`):** `postgresql://postgres:revansh@localhost:5432/india_chamber`

**Development Database:** SQLite 3
- **Location:** `C:/Users/dell/Desktop/IC-/main/db.sqlite3`
- **Size:** 495 KB (test data present)
- **Fallback:** Used only when DEBUG=True and DATABASE_URL not set (lines 193-200)

**Critical Database Security Issues:**

🔴 **CRITICAL: Exposed Database Credentials**
- **File:** `.env:9` (committed to repository)
- **Username:** `postgres`
- **Password:** `revansh` (weak, exposed)
- **Impact:** Full database compromise if repository is public or accessed by unauthorized parties

🔴 **CRITICAL: No SSL/TLS for Database Connections**
- **Missing Configuration:** `sslmode=require` parameter not present in DATABASE_URL
- **Impact:** Data transmitted in plaintext between application and database
- **Vulnerability:** Man-in-the-middle attacks can intercept queries and results

⚠️ **No Connection Pooling:**
- Django's default database connection behavior (open/close per request)
- Performance and security impact under high load
- Recommendation: Implement persistent connections or use PgBouncer

⚠️ **No Database-Level Encryption at Rest:**
- No Transparent Data Encryption (TDE) configured
- Sensitive data (passwords, OTPs, PII) stored in plaintext database fields
- Database backup files contain unencrypted sensitive data

**Query Safety Analysis:**

✅ **100% Django ORM Usage - NO Raw SQL in Views**
- Searched entire codebase for patterns: `raw.*sql|execute|cursor`
- Found 7 files with these patterns - **ALL are setup/migration scripts** (out of scope)
- Example secure queries:
  - `app/views.py:126`: `ReferralCode.objects.select_related('owner_user').get(code_hash=input_hash)`
  - `authentication/views.py:123`: `User.objects.get(email=email)`
- **Result:** Zero SQL injection vectors in network-accessible code

**Access Controls:**

✅ **Django Admin Protection:**
- Multi-factor authentication enforced (`admin_mfa` app)
- Django-Axes: 20 failed login attempts → 1-hour lockout (settings.py:364-376)
- Django-Defender: Brute force protection (settings.py:381-387)
- Custom hidden admin URL: `/icham-sec-portal/` (not standard `/admin/`)

❌ **Database User Permissions Not Configured:**
- Single `postgres` superuser account used
- No separate read-only users for reporting
- No principle of least privilege at database level

### Data Flow Security

**Sensitive Data Inventory:**

1. **User Credentials:**
   - Passwords: PBKDF2-SHA256 hashed (Django default, 260,000 iterations)
   - OTP Codes (Admin): SHA-256 hashed with unique salts (`admin_mfa/models.py:14-15`)
   - OTP Codes (Password Reset): ⚠️ **Stored in plaintext** (`authentication/models.py:12`)
   - Email Verification Tokens: UUID4, 24-hour expiry, stored plaintext

2. **Personally Identifiable Information (PII):**
   - User profiles: Names, emails, phone numbers, addresses (`Users/models.py:7-25`)
   - Contact forms: Full name, email, phone, organization, messages (`app/models.py:289-318`)
   - Membership applications: Full contact details, organization info, uploaded documents (`app/models.py:320-408`)
   - Event registrations: Personal info, dietary requirements (health data), accommodation needs (`platforms/models.py:89-118`)

3. **Uploaded Documents:**
   - Balance sheets, incorporation certificates, tax certificates
   - Storage: `media/membership_docs/{org_name}/{filename}`
   - Validation: PDF only, 10MB max, extension and content verification

4. **API Keys and Secrets:**
   - Django SECRET_KEY: ⚠️ **Exposed in `.env:3`**
   - Database password: ⚠️ **Exposed in `.env:9`**
   - Gmail SMTP password: ⚠️ **Exposed (commented) in `.env:42-43`**
   - Microsoft Graph API credentials: Empty (settings.py:278-289)
   - reCAPTCHA keys: Test keys present (acceptable for development)

**Data Encryption Analysis:**

**Passwords:**
✅ **File:** Django's `django.contrib.auth.hashers` (default configuration)
- **Algorithm:** PBKDF2-SHA256
- **Iterations:** 260,000 (Django 4.2+ default)
- **Salt:** Automatically generated per password
- **Storage Format:** `pbkdf2_sha256$260000$salt$hash`
- **Note:** No custom `PASSWORD_HASHERS` configuration found in settings.py

⚠️ **Recommendation:** Consider Argon2 for enhanced security:
```python
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
]
```

**Admin OTPs (Excellent Implementation):**
✅ **File:** `admin_mfa/models.py:9-137`
- **Hashing:** SHA-256 with unique 32-character salt per OTP (lines 14-15)
- **Hash Input:** OTP + salt + user_id + SECRET_KEY (lines 26-30)
- **Verification:** Timing-attack resistant using `secrets.compare_digest()` (line 115)
- **Expiry:** 5 minutes (line 71)
- **Lockout:** 3 failed attempts → 15-minute lockout (lines 127-133)

🔴 **Password Reset OTPs (Security Issue):**
❌ **File:** `authentication/models.py:12`
- **Storage:** Plaintext 6-digit code
- **Impact:** Database compromise exposes all active password reset OTPs
- **Recommendation:** Migrate to hashed OTP approach used in admin MFA

**Sessions:**
✅ **Encryption:** Django session framework uses HMAC-SHA256 with SECRET_KEY
- **Storage:** Database table `django_session`
- **Cookie:** Signed session ID only (encrypted data server-side)
- **Tamper Protection:** HMAC signature prevents modification

**Field-Level Encryption:**
❌ **NOT IMPLEMENTED** - No encrypted fields for PII
- Sensitive data (addresses, phone numbers, dietary requirements) stored in plaintext
- Database backup compromise fully exposes all PII
- **Recommendation:** Implement `django-encrypted-model-fields` or `django-fernet-fields`

**TLS/SSL Configuration:**
✅ **Production HTTPS Settings** (`settings.py:259-270`):
- Line 260: `SECURE_HSTS_INCLUDE_SUBDOMAINS = True`
- Line 261: `SECURE_HSTS_SECONDS = 31536000` (1 year)
- Line 262: `SECURE_HSTS_PRELOAD = True`
- Line 263: `SESSION_COOKIE_SECURE = True`
- Line 264: `CSRF_COOKIE_SECURE = True`
- Line 265: `SECURE_SSL_REDIRECT = True` (force HTTPS)

⚠️ **Development Configuration:**
- Lines 268-270: All security features disabled when DEBUG=True (expected behavior)

### Multi-tenant Data Isolation

**Status:** **NOT IMPLEMENTED** (single-tenant application)

**Organization Field Analysis:**
- `Users.organization` (line `Users/models.py:22`): CharField, not ForeignKey
- No Organization model with relationships
- No automatic query filtering by organization
- Users in different organizations can potentially access each other's data if views don't filter properly

**IDOR Protection Available (Manual):**
- `core/security_validators.py:264-302` - `IDORProtection.validate_object_access()`
- Lines 283-285: Checks `obj.user != user`
- Lines 292-295: Checks `obj.organization != user.organization`
- **Critical:** Requires manual invocation in each view - not automatically enforced

**Risk Assessment:** MEDIUM - Application is designed for single organization, but organization field suggests future multi-tenancy plans requiring hardening

---

## 5. Attack Surface Analysis

### External Entry Points (Public Interface)

**Total Network-Accessible Endpoints:** 74+

#### Public Endpoints (No Authentication Required)

**Category 1: Homepage & Main Pages**
- `GET /` - Homepage (`app/views.py:182`)
- `GET /home/` - Alternative homepage URL
- `GET /robots.txt` - Search engine directives
- `GET /static/` - Static files (CSS, JS, images) served via WhiteNoise
- `GET /media/` - User-uploaded media files ⚠️ **Public access if not protected**

**Category 2: Content Delivery (60+ Endpoints)**
- **ONIC Module** (5 endpoints): `/onic/`, `/onic/about/`, `/onic/standards/`, `/onic/services/`, `/onic/partners/`
- **About Section** (2 endpoints): `/about/`, `/about/<slug>/`
- **Platforms** (14 endpoints): `/platforms/`, `/platforms/india-investor-hub/`, `/platforms/india-health-dialogue-v2/`, `/platforms/rural-economic-forum/`, etc.
- **Programs** (3 endpoints): `/programs/`, `/programs/entrepreneurship/`, `/programs/<slug>/`
- **Centers** (6 endpoints): `/centers/usa/`, `/centers/germany/`, `/centers/singapore/`, `/centers/uae/`, `/centers/russia/`, `/centers/<slug>/`
- **Events** (3 endpoints): `/events/`, `/events/gallery/`, `/events/<slug>/`
- **Governance** (2 endpoints): `/governance/`, `/governance/<slug>/`
- **Terms & Conditions** (2 endpoints): `/terms-conditions/`, `/terms-conditions/<slug>/`
- **API Info** (2 endpoints): `/api/`, `/api/<slug>/` (informational pages, not REST APIs)
- **Reports** (5 endpoints): `/nutritional-security-report/`, `/assistive-technology-report/`, `/new-economy-report/`, `/quantum-ayurveda-report/`, `/tech-innovation-corridors/`
- **Partnerships** (9 endpoints): `/partnerships/`, `/partnerships/documents/appreciation-letter/`, etc.
- **Media Room** (5 endpoints): `/demo/`, `/overview/`, `/media-room/`, `/news/`, `/press-release/`, `/engagements/`

**Security Analysis:**
✅ All content endpoints use Django templates with automatic XSS escaping
✅ No user input processing (read-only content delivery)
⚠️ Potential DDoS vector due to database queries on each request (no caching detected)

#### Public Form Submission Endpoints (Critical Attack Surface)

**1. Contact Form**
- **Endpoint:** `POST /contact/`
- **File:** `app/views.py:405-469`
- **Methods:** GET (display form), POST (submit)
- **Form Fields:** full_name, email, phone, organization, subject, message
- **Protection Mechanisms:**
  - ✅ CSRF token required (line 415)
  - ✅ Rate limiting: 30 requests/minute per IP (settings.py:27)
  - ✅ Email validation: Comprehensive validation with temporary email blocking (lines 428-439)
  - ✅ Input sanitization: InputSanitizer applied to all text fields (lines 446-451)
  - ✅ SQL injection protection: Django ORM (line 454)
- **Vulnerabilities:**
  - ⚠️ No reCAPTCHA (unlike auth endpoints)
  - ⚠️ Email bombing potential (can submit 30 forms/minute)
  - ⚠️ Message field stores unsanitized HTML if CKEditor used

**2. Membership Application (with File Uploads)**
- **Endpoint:** `POST /join/`
- **File:** `app/views.py:188-283`
- **Methods:** GET (display form), POST (submit with files)
- **Form Fields:** 
  - Personal: contact details, organization details
  - Documents: balance_sheet, incorporation_certificate, tax_certificate (PDF only, max 10MB each)
- **Protection Mechanisms:**
  - ✅ CSRF token required
  - ✅ Rate limiting: 20 requests/minute per IP (settings.py:28)
  - ✅ Email validation with temporary email blocking (lines 209-220)
  - ✅ File validation: 
    - Extension check: PDF only (lines 243-260)
    - Size limit: 10MB per file (line 247)
    - Magic byte validation: `SecureFileUploadValidator` (line 243)
  - ✅ Filename sanitization: `sanitize_filename()` (line 266)
  - ✅ Storage path: `media/membership_docs/{org_name}/{filename}` (app/models.py:372-376)
- **Vulnerabilities:**
  - ⚠️ No reCAPTCHA protection
  - ⚠️ Disk space exhaustion: 20 requests/min × 30MB = 600MB/minute potential upload
  - ⚠️ No per-user upload quota
  - ⚠️ Referral code validation has separate rate limit (10 attempts/15min) - potential bypass

**3. REF Registration (Summit Registration)**
- **Endpoint:** `POST /platforms/ref-2026-registration/`
- **File:** `platforms/views.py:77-120`
- **Methods:** GET (display form), POST (submit)
- **Form Fields:** full_name, email, phone, organization, position, country, area_of_interest, dietary_requirements, accommodation_needed, payment_mode
- **Protection Mechanisms:**
  - ✅ CSRF token required
  - ✅ Rate limiting: 20 requests/minute per IP (settings.py:29)
  - ✅ Email validation with temporary email blocking
  - ✅ Input sanitization on all fields
- **Vulnerabilities:**
  - ⚠️ No reCAPTCHA protection
  - ⚠️ Payment processing not implemented (line 111: "No payment logic yet implemented")
  - ⚠️ Dietary requirements (health data) stored without encryption

**4. Referral Code Validation API**
- **Endpoint:** `POST /api/validate-referral/`
- **File:** `app/views.py:65-173`
- **Method:** POST only (JSON API)
- **Protection Mechanisms:**
  - ✅ CSRF token required
  - ✅ Rate limiting: 10 attempts per 15 minutes per IP (line 82)
  - ✅ Input sanitization: Alphanumeric + hyphens only (line 90)
  - ✅ Hash-based lookup: SHA-256 (line 98)
  - ✅ Timing-attack safe: `secrets.compare_digest()` (line 103)
  - ✅ Audit logging: All attempts logged (lines 124-167)
  - ✅ Generic error messages: No information disclosure (lines 110-115)
- **Security:** Excellent implementation, no vulnerabilities detected

#### Authenticated User Endpoints

**Authentication Endpoints (7 total):**
1. `POST /auth/login/` - User login (`authentication/views.py:103-147`)
   - Protection: reCAPTCHA, rate limit (30/min), Axes lockout, email verification check
2. `POST /auth/signup/` - User registration (`authentication/views.py:150-250`)
   - Protection: reCAPTCHA, rate limit (20/min), password validators, temporary email blocking
3. `POST /auth/logout/` - Session termination (`authentication/views.py:455-458`)
4. `POST /auth/forgot-password/` - Password reset request (`authentication/views.py:253-320`)
   - Protection: reCAPTCHA, timing-attack prevention, generic responses
5. `POST /auth/verify-otp/` - OTP verification (`authentication/views.py:323-361`)
   - Protection: Session validation, 10-minute expiry, single-use tokens
6. `POST /auth/reset-password/` - Set new password (`authentication/views.py:364-406`)
   - Protection: Session validation, password strength requirements
7. `GET /auth/verify-email/<token>/` - Email verification callback (`authentication/views.py:409-452`)
   - Protection: UUID4 token, 24-hour expiry, single-use

**Security Analysis:**
✅ All authentication endpoints use reCAPTCHA v2 with SSRF-protected validation
✅ Rate limiting prevents brute force attacks
✅ Email verification required before login access
✅ Password strength validation: 10-char minimum + complexity requirements
⚠️ Session fixation risk: Session ID not rotated after successful login

#### Admin/Privileged Endpoints

**Admin Panel Access:**
- **URL:** `/icham-sec-portal/` (custom hidden URL, not standard `/admin/`)
- **File:** `core/urls.py:32`
- **Requirements:**
  1. User must have `is_staff=True` permission
  2. Must complete MFA verification (`admin_mfa/middleware.py:24-60`)
- **MFA Verification Endpoint:**
  - `POST /icham-sec-portal/mfa/` (`admin_mfa/views.py:47-197`)
  - Protection: SHA-256 hashed OTPs, 5-minute expiry, 3-attempt lockout, comprehensive audit logging

**Security Analysis:**
✅ Non-standard admin URL provides obscurity (defense-in-depth)
✅ Mandatory MFA for all admin access
✅ Hashed OTP implementation prevents OTP theft from database
✅ Timing-attack resistant verification
✅ Comprehensive audit trail for all MFA attempts

### Internal Service Communication

**Status:** **NO INTERNAL SERVICE COMMUNICATION DETECTED**

This is a monolithic application with no microservices architecture. All components run within the same Django process and share:
- Same database connection
- Same SECRET_KEY
- Same session store
- Same memory space

**External Service Communications (Outbound Only):**

1. **Google reCAPTCHA Verification:**
   - **Destination:** `https://www.google.com/recaptcha/api/siteverify`
   - **File:** `authentication/views.py:51-80`
   - **Protection:** SSRF validation before request (line 63)
   - **Timeout:** 10 seconds (line 74)
   - **User Input:** Only in POST body (reCAPTCHA response token), not URL

2. **Microsoft Graph API (Planned):**
   - **Destinations:** 
     - `https://login.microsoftonline.com` (OAuth token)
     - `https://graph.microsoft.com` (email sending)
   - **File:** `core/services/microsoft_email.py`
   - **Status:** Configured but not fully implemented
   - **Security:** Hardcoded URLs, no user input in requests

**Trust Boundaries:**
- **External → Django:** All requests pass through 18-layer middleware stack
- **Django → Database:** Database credentials in environment variables (exposed in `.env`)
- **Django → External Services:** SSRF protection applied to all outbound requests

### Input Validation Patterns

**Centralized Input Sanitization:**

**File:** `core/input_sanitizer.py`

**Methods:**

1. **Text Sanitization** (lines 38-96):
   ```python
   @staticmethod
   def sanitize_text(text, max_length=None, allow_newlines=True)
   ```
   - Removes null bytes, control characters
   - Optionally removes newlines
   - Truncates to max_length
   - Usage: Names, organization names, subjects

2. **Email Sanitization** (lines 99-123):
   ```python
   @staticmethod
   def sanitize_email(email)
   ```
   - Converts to lowercase
   - Removes whitespace
   - Validates email format
   - Validates against temporary email domains
   - Usage: All email input fields

3. **Phone Sanitization** (lines 126-142):
   ```python
   @staticmethod
   def sanitize_phone(phone)
   ```
   - Allows: digits, spaces, +, (), -
   - Removes all other characters
   - Usage: Phone number fields

4. **Rich Text Sanitization** (lines 145-165):
   ```python
   @staticmethod
   def sanitize_html(html_content)
   ```
   - Uses `bleach` library
   - Allowed tags: p, br, strong, em, u, a, ul, ol, li, h1-h6 (lines 18-31)
   - Allowed attributes: href, title (for `<a>` tags)
   - Strips all JavaScript, event handlers, dangerous tags
   - Usage: CKEditor content, admin replies

5. **Filename Sanitization** (lines 168-193):
   ```python
   @staticmethod
   def sanitize_filename(filename)
   ```
   - Removes path separators (/, \, ..)
   - Removes null bytes
   - Limits to alphanumeric, dots, hyphens, underscores
   - Prevents double extensions (.php.jpg)
   - Generates random filename if too dangerous
   - Usage: File uploads

**Email Validation:**

**File:** `core/email_validator.py`

**Comprehensive Validation** (function details not fully visible, referenced in views):
- Format validation (RFC 5322)
- Domain validation
- Temporary/disposable email blocking
- MX record checking (likely implemented)
- Usage: Login, signup, contact forms, membership applications

**Form-Level Validation:**

All forms use Django's form validation framework:
- Field-level validators: `validators=[validate_email, validate_phone]`
- Model-level validation: `clean()` methods
- Example: `Users/models.py:7-25` - Custom USER model with field validators

**Middleware-Level Input Checking:**

**AutoSecurityMiddleware** (`core/advanced_security_middleware.py:24-153`):

1. **Path Traversal Detection** (lines 67-84):
   - Checks file-related parameters: file, path, filename, document, attachment
   - Blocks: `..`, `./`, absolute paths
   - Returns HTTP 400 with generic error

2. **Command Injection Detection** (lines 86-104):
   - Checks command-related parameters: cmd, command, exec, shell
   - Blocks shell metacharacters: `;`, `|`, `&`, `$()`, backticks
   - Returns HTTP 400

3. **HTTP Parameter Pollution** (lines 106-112):
   - Ensures parameters appear only once in query string
   - Prevents HPP attacks
   - Returns HTTP 400

4. **SQL Injection Pattern Detection** (lines 131-143):
   - Logs suspicious SQL patterns in URLs (detection only, not blocking)
   - Patterns: SELECT, UNION, OR 1=1, etc.
   - Logs to security.log for manual review

**Security Analysis:**
✅ Multi-layer input validation (form → view → middleware)
✅ Context-aware sanitization (email vs phone vs filename)
✅ Comprehensive blocklists for dangerous patterns
✅ XSS prevention via bleach library for rich text
✅ Path traversal and command injection automatically blocked
⚠️ SQL injection detection is logging-only (not blocking) - acceptable due to ORM usage

### Background Processing

**Status:** **NO BACKGROUND PROCESSING DETECTED**

**Analysis:**
- No Celery integration found
- No Redis Queue (RQ) detected
- No Huey or other task queue systems
- No `@task` or `@shared_task` decorators found
- No asynchronous job processing

**Email Sending:**
- Synchronous email sending in request-response cycle
- **File:** `authentication/email_utils.py` uses `send_mail()` (blocking)
- **Impact:** Email sending delays HTTP response times
- **Recommendation:** Implement asynchronous email sending with Celery

**Potential Background Jobs (Not Implemented):**
- Email notifications: Currently synchronous
- File processing: Currently synchronous during upload
- Database cleanup: No scheduled jobs detected
- Report generation: No background report generation

**Security Implications:**
✅ No background job attack surface (no job injection vulnerabilities)
✅ No job queue poisoning risks
⚠️ Synchronous operations can cause request timeouts (DoS vector)

---

## 6. Infrastructure & Operational Security

### Secrets Management

**Method:** Environment Variables + Files (python-decouple)

**Configuration File:** `core/settings.py:15`
```python
from decouple import config
```

**Environment Variable Loading:**
- Lines 27-32: SECRET_KEY validation (raises error if not set)
- Lines 242-243: reCAPTCHA keys loaded via `config()`
- Lines 278-289: Microsoft Graph API credentials

🔴 **CRITICAL SECURITY ISSUES:**

**1. Exposed Secrets in Repository:**

**File: `.env` (Development)**
- Line 3: `SECRET_KEY=*l=qd-oa)6q5s^s88wjxaua@-x-=ic=)p#ogkm@7)nk)dny$sq` ⚠️ **EXPOSED**
- Line 9: `DATABASE_URL=postgresql://postgres:revansh@localhost:5432/india_chamber` ⚠️ **PASSWORD EXPOSED**
- Lines 42-43: Gmail SMTP password (commented but visible): `mvczokrdgxrfgphp`

**File: `.env.postgres`**
- Line 3: Identical SECRET_KEY ⚠️ **DUPLICATED**
- Line 9: Identical database credentials ⚠️ **DUPLICATED**
- Line 19: Gmail password **FULLY VISIBLE** (not commented): `mvcz okrd gxrf gphp`

**File: `.env.production`**
- ✅ Template only with placeholders
- ✅ Instructions for generating new SECRET_KEY
- ✅ No actual secrets present

**2. Weak Database Password:**
- Password: `revansh` (likely a name, not complex)
- No special characters, no numbers
- Easy dictionary attack target

**3. Hardcoded Salts:**
- **File:** `app/models.py:120`
  ```python
  salt = "IChamber_Referral_2024_SecureSalt"  # Hardcoded
  ```
- Should be in environment variables for rotation capability

**4. No Secret Rotation Mechanism:**
- No documentation for secret rotation
- No scripts for automated rotation
- Changing SECRET_KEY would invalidate all sessions and signatures

**Impact Assessment:**
🔴 **CRITICAL:** If repository is public or accessed by unauthorized parties:
- Attackers can forge session cookies and CSRF tokens
- Database compromise with exposed credentials
- Email account takeover with Gmail password
- All signed data (referral codes, URLs) can be forged

**Immediate Remediation Required:**
```bash
# 1. Remove .env files from git history
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env .env.postgres" \
  --prune-empty --tag-name-filter cat -- --all

# 2. Generate new SECRET_KEY
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 3. Generate new database password
openssl rand -base64 32

# 4. Rotate all secrets immediately
# 5. Audit repository access logs
# 6. Monitor for unauthorized access
```

### Configuration Security

**Environment Separation:**

**Development Configuration** (`settings.py` when `DEBUG=True`):
- Line 47: `DEBUG = config('DEBUG', default=False, cast=bool)`
- Lines 48-51: `ALLOWED_HOSTS = ['*']` when DEBUG=True ⚠️ **DANGEROUS**
- Lines 193-200: SQLite allowed when DEBUG=True
- Lines 268-270: Security features disabled (expected for development)

**Production Configuration** (`settings.py` when `DEBUG=False`):
- Line 203: `DATABASE_URL` required (raises error if missing)
- Lines 260-266: HTTPS enforcement, HSTS, secure cookies
- Lines 53-62: Specific ALLOWED_HOSTS whitelist
- Line 265: `SECURE_SSL_REDIRECT = True` forces HTTPS

**Security Headers (Application Level):**

🔍 **Infrastructure Configuration Search:** No Nginx, Kubernetes Ingress, or CDN configuration files found

**Security headers are configured at the Django application level ONLY:**

**File:** `core/advanced_security_middleware.py:198-262`

| Header | Value | Line | Purpose |
|--------|-------|------|---------|
| `X-Frame-Options` | `DENY` | 208 | Prevents clickjacking |
| `X-Content-Type-Options` | `nosniff` | 211 | Prevents MIME sniffing |
| `X-XSS-Protection` | `1; mode=block` | 214 | Legacy XSS filter |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | 217 | Controls referrer info |
| `Permissions-Policy` | Restrictive (no geolocation, microphone, camera) | 220-229 | Disables browser features |
| `Content-Security-Policy` | Comprehensive (see below) | 233-247 | XSS/injection prevention |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains; preload` | 251 | HTTPS enforcement (production only) |
| `Cross-Origin-Opener-Policy` | `same-origin` | 254 | Cross-origin isolation |
| `Cross-Origin-Resource-Policy` | `same-origin` | 257 | Resource access control |
| `Cross-Origin-Embedder-Policy` | `require-corp` | 260 | Embedding control |

**Content Security Policy (CSP):**

**File:** `core/settings.py:533-583`

```python
CONTENT_SECURITY_POLICY = {
    'DIRECTIVES': {
        'default-src': ("'self'",),
        'script-src': ("'self'", "'unsafe-inline'", "cdn.jsdelivr.net", "code.jquery.com", 
                       "stackpath.bootstrapcdn.com", "www.google.com", "www.gstatic.com"),
        'style-src': ("'self'", "'unsafe-inline'", "fonts.googleapis.com", "cdn.jsdelivr.net",
                      "stackpath.bootstrapcdn.com"),
        'font-src': ("'self'", "fonts.googleapis.com", "fonts.gstatic.com"),
        'img-src': ("'self'", "data:", "https:", "blob:"),
        'connect-src': ("'self'", "www.google.com"),
        'frame-src': ("'self'", "www.google.com"),
        'object-src': ("'none'",),
        'base-uri': ("'self'",),
        'form-action': ("'self'",),
        'frame-ancestors': ("'none'",),
        'upgrade-insecure-requests': True
    }
}
```

⚠️ **CSP Weaknesses:**
- `'unsafe-inline'` for scripts and styles weakens XSS protection
- Allows broad `https:` for images (potential data exfiltration)
- Multiple CDNs whitelisted (supply chain attack vector)
- **Recommendation:** Use nonces or hashes instead of `'unsafe-inline'`

**HSTS Configuration:**

**File:** `core/settings.py:260-262`
```python
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_PRELOAD = True
```

✅ **Eligible for HSTS preload list** (hstspreload.org)
✅ **1-year max-age** meets preload requirements
✅ **includeSubDomains** protects all subdomains

**Cache-Control Headers:**

🔍 **Search Results:** No infrastructure configuration files found (no Nginx, CDN configs)

**Django Static Files Configuration:**
- **File:** `settings.py:234-240`
- Line 234: `STATIC_ROOT = BASE_DIR / 'staticfiles'`
- Line 237: `STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'`

**WhiteNoise Cache Headers (Automatic):**
- Immutable static files get `Cache-Control: max-age=31536000, immutable`
- Non-versioned files get `Cache-Control: max-age=60`
- Compressed files (gzip, brotli) served automatically

⚠️ **Missing:** No explicit `Cache-Control` headers for sensitive endpoints (should have `no-store, no-cache, must-revalidate`)

### External Dependencies

**Dependency Management Status:**

🔴 **CRITICAL: No requirements.txt file found**

**Installed Packages (from documentation):**
```
Django==5.2.6
python-decouple==3.8
WhiteNoise==6.5.0
Gunicorn==21.2.0
dj-database-url==2.1.0
django-ratelimit==4.1.0
psycopg2-binary
django-crispy-forms==2.5
crispy-bootstrap4==2025.6
django-ckeditor==6.7.0
django-import-export==3.3.5
django-extensions==3.2.3
Pillow==12.0.0
django-axes (version unknown)
django-defender (version unknown)
django-csp (version unknown)
bleach (version unknown)
requests (version unknown)
```

**Third-Party Services:**

1. **Google reCAPTCHA v2:**
   - **Purpose:** Bot protection on auth forms
   - **Integration:** `authentication/views.py:51-80`
   - **Data Shared:** Client IP, reCAPTCHA response token
   - **Security:** SSRF-protected validation
   - **Risk:** LOW - Google service, well-established

2. **Microsoft Graph API (Planned):**
   - **Purpose:** Email sending via Office 365
   - **Integration:** `core/services/microsoft_email.py`
   - **Status:** Configured but not fully implemented
   - **Credentials:** Environment variables (currently empty)
   - **Risk:** MEDIUM - OAuth credentials stored in environment variables

3. **CDN Dependencies (Frontend):**
   - cdn.jsdelivr.net (JavaScript libraries)
   - code.jquery.com (jQuery)
   - stackpath.bootstrapcdn.com (Bootstrap)
   - fonts.googleapis.com (Google Fonts)
   - fonts.gstatic.com (Google Fonts)
   - **Risk:** HIGH - Supply chain attack vector, no Subresource Integrity (SRI) hashes

**Security Implications:**

🔴 **No Dependency Pinning:**
- No `requirements.txt` with exact versions
- Risk of supply chain attacks via dependency confusion
- Unpredictable deployments (latest versions may introduce breaking changes or vulnerabilities)
- Cannot reproduce environment

⚠️ **Potential Vulnerabilities:**
- `Pillow` has history of vulnerabilities (needs regular updates)
- `django-ckeditor` can introduce XSS if not properly configured
- `django-import-export` can expose sensitive data in exports

❌ **No Vulnerability Scanning:**
- No `safety check` or `pip-audit` in workflow
- No automated dependency updates (Dependabot, Renovate)
- No CI/CD pipeline for security scanning

❌ **Missing SRI for CDN Resources:**
- No Subresource Integrity hashes on `<script>` and `<link>` tags
- CDN compromise could inject malicious code
- **Example Fix:**
  ```html
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"
          integrity="sha384-geWF76RCwLtnZ8qwWowPQNguL3RmwHVBC9FhGdlKrxdiJJigb/j/68SIy3Te4Bkz"
          crossorigin="anonymous"></script>
  ```

**Recommendations:**
```bash
# 1. Create requirements.txt with pinned versions
pip freeze > requirements.txt

# 2. Regular security audits
pip install safety pip-audit
safety check
pip-audit

# 3. Automated updates
# Add .github/dependabot.yml:
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
```

### Monitoring & Logging

**Security Logging Configuration:**

**File:** `core/settings.py:445-526`

**Log Files:**
- Line 485: `logs/django.log` - General application logs
- Line 491: `logs/security.log` - Security events only
- Line 497: `logs/errors.log` - Error-level logs

**Loggers:**

| Logger Name | Level | Handlers | Purpose | Line |
|-------------|-------|----------|---------|------|
| `django` | INFO | file, console | All Django events | 501-505 |
| `django.security` | WARNING | security_file, console | Security events | 509-513 |
| `security` | WARNING | security_file, console | Custom security events | 517-520 |
| `axes` | WARNING | security_file | Login attempt tracking | 521-523 |
| `defender` | WARNING | security_file | Brute force protection | 524-526 |

**Logged Security Events:**

✅ **Authentication Events:**
- All login attempts (success/failure) - `authentication/models.py:30-37` (LoginAttempt model)
- Failed authentication with IP and timestamp
- Password reset requests
- Email verification attempts
- MFA attempts - `admin_mfa/models.py:216-256` (MFALoginAttempt model)

✅ **Attack Detection:**
- Path traversal attempts - `core/advanced_security_middleware.py:67-84`
- Command injection attempts - `core/advanced_security_middleware.py:86-104`
- SQL injection patterns - `core/advanced_security_middleware.py:131-143`
- SSRF attempts - `core/security_validators.py:75, 92, 127`
- IDOR attempts - `core/security_validators.py:285`
- Suspicious User-Agents - `core/advanced_security_middleware.py:116-128`

✅ **Rate Limiting:**
- Rate limit violations logged - `core/security_middleware.py:53`
- Honeypot detections logged - `core/security_middleware.py:176`

✅ **Referral Code Validation:**
- All validation attempts logged with IP, result, timestamp - `app/views.py:124-167`

**Audit Trail Models (Database):**
1. `LoginAttempt` (`authentication/models.py:30-37`) - Tracks all login attempts
2. `ReferralValidationAttempt` (`app/models.py:178-241`) - Tracks referral code validations
3. `MFALoginAttempt` (`admin_mfa/models.py:216-256`) - Tracks MFA attempts with IP and user agent

**Security Implications:**

✅ **Strengths:**
- Comprehensive security event logging
- Dedicated security log file
- Database audit trails for critical operations
- Attack pattern detection and logging

❌ **Weaknesses:**
1. **Local Log Storage Only:**
   - Logs stored on application server (not tamper-proof)
   - Attacker with server access can delete logs
   - No centralized log aggregation (ELK, Splunk, CloudWatch)

2. **No Log Rotation Configured:**
   - Log files grow indefinitely
   - Potential disk space exhaustion
   - **Recommendation:** Implement `logging.handlers.RotatingFileHandler` or `TimedRotatingFileHandler`

3. **No Real-Time Alerting:**
   - Security events logged but not actively monitored
   - No alerts for critical events (repeated failed logins, SQL injection attempts)
   - **Recommendation:** Integrate with SIEM or implement alert system

4. **No Data Access Logging:**
   - Who accessed what data is not logged
   - No audit trail for data modifications
   - No compliance with audit requirements for sensitive data access

5. **Sensitive Data in Logs:**
   - Email addresses logged in login attempts (necessary but sensitive)
   - IP addresses logged (PII under GDPR)
   - **Recommendation:** Implement log sanitization for PII

**Recommendations:**
```python
# Add log rotation:
'handlers': {
    'security_file': {
        'class': 'logging.handlers.RotatingFileHandler',
        'filename': 'logs/security.log',
        'maxBytes': 10485760,  # 10MB
        'backupCount': 10,
    },
}

# Implement centralized logging (ELK Stack):
'handlers': {
    'logstash': {
        'class': 'logstash.TCPLogstashHandler',
        'host': 'logstash.example.com',
        'port': 5959,
        'version': 1,
    },
}
```

---

## 7. Overall Codebase Indexing

The India Chamber of Commerce Django application is a well-organized monolithic web application with **228 Python files** across 20+ Django apps, following standard Django project conventions. The codebase demonstrates sophisticated security architecture with a custom-built defense-in-depth approach that extends Django's built-in protections.

**Directory Structure & Organization:**

The project uses Django's standard app-based organization pattern, where each functional area is isolated into its own Django app with models, views, templates, and URLs. The core directory serves as the project configuration hub and houses critical security infrastructure that applies globally across all apps.

```
main/                           # Project root (C:/Users/dell/Desktop/IC-/main/)
├── core/                       # Project configuration & global security layer (8 files)
│   ├── settings.py            # Central configuration: DB (178-203), sessions (251-270), logging (445-526)
│   ├── urls.py                # Root URL routing with custom admin URL (line 32: /icham-sec-portal/)
│   ├── wsgi.py                # WSGI application entry point for Gunicorn
│   ├── security_middleware.py           # Rate limiting, security logging, honeypot detection
│   ├── advanced_security_middleware.py  # Path traversal, CSRF bypass prevention, comprehensive headers
│   ├── security_validators.py           # SSRF, IDOR, open redirect, XXE protection classes
│   ├── secure_file_upload.py           # Magic byte validation for uploaded files
│   ├── input_sanitizer.py              # Context-aware input sanitization (text, email, HTML, filenames)
│   ├── email_validator.py              # Email format validation, temporary email blocking
│   └── services/
│       └── microsoft_email.py          # MS Graph API integration for email (OAuth, sending)
│
├── app/                        # Main application module (homepage, forms, memberships, referrals)
│   ├── models.py               # 6 models: Contact, MembershipApplication, ReferralCode (SHA-256 hashed), etc.
│   ├── views.py                # 20+ views: contact form (405-469), membership (188-283), referral validation (65-173)
│   ├── urls.py                 # URL routing for main pages, forms, reports
│   ├── forms.py                # Contact and membership form validation
│   └── templates/              # HTML templates for main pages
│
├── authentication/             # User authentication & account management (7 files)
│   ├── models.py               # LoginAttempt, PasswordResetOTP (plaintext OTPs ⚠️), EmailVerification (UUID tokens)
│   ├── views.py                # Login (103-147), signup (150-250), password reset flow (253-406), email verification (409-452)
│   ├── urls.py                 # Auth routing: /auth/login/, /auth/signup/, /auth/logout/, /auth/forgot-password/
│   ├── forms.py                # Login, signup, password reset forms with custom validators
│   ├── email_utils.py          # Sends verification and password reset emails (synchronous)
│   └── templates/              # Auth pages: login, signup, forgot password, email verification
│
├── Users/                      # Custom user model (extends Django AbstractUser)
│   ├── models.py               # USER model: email_verified, phone_verified, is_admin, organization, Address fields
│   ├── admin.py                # Django admin configuration for user management
│   └── views.py                # User profile views (currently minimal)
│
├── admin_mfa/                  # Admin multi-factor authentication system (8 files)
│   ├── models.py               # AdminOTP (SHA-256 hashed with salt, 5-min expiry), AdminMFASettings (backup codes hashed)
│   │                           # MFALoginAttempt (comprehensive audit trail with IP, user agent)
│   ├── views.py                # MFA verification (47-197): OTP generation, verification, backup codes
│   ├── middleware.py           # Enforces MFA for all admin access (24-60), checks mfa_verified session flag
│   ├── urls.py                 # MFA routing: /icham-sec-portal/mfa/
│   ├── admin.py                # Read-only admin interfaces for OTP and MFA logs
│   └── templates/              # MFA verification page
│
├── platforms/                  # Business initiatives & event registration (6 files)
│   ├── models.py               # Platform, REFSummit, REFRegistration (event attendee info, dietary requirements)
│   ├── views.py                # REF 2026 registration (77-120), platform pages (13-73)
│   ├── urls.py                 # Platform routing: /platforms/, /platforms/ref-2026-registration/
│   └── templates/              # Platform and registration pages
│
├── programs/                   # Educational programs module
├── governance/                 # Organizational structure & leadership
├── events/                     # Event management & gallery
├── centers/                    # International presence (USA, Germany, Singapore, UAE, Russia)
├── contact/                    # Contact form submissions (separate from app module)
├── about/                      # About pages & organizational information
├── api/                        # Limited REST API endpoints (informational pages, not true API)
├── onic/                       # One Nutrition Intelligence Centre specialized module
├── newsletter/                 # Newsletter subscription management
├── terms_conditions/           # Legal pages (terms, privacy policy)
│
├── media/                      # User-uploaded files (NOT in git, .gitignore:9)
│   └── membership_docs/        # Membership application documents (PDFs)
│       └── {org_name}/         # Organized by organization
│
├── static/                     # Project static files (CSS, JS, images, documents)
│   ├── assets/                 # Core assets
│   ├── css/                    # Stylesheets
│   ├── js/                     # JavaScript files (homepage.js:415-423 has XSS sink with innerHTML)
│   ├── documents/              # Static documents
│   ├── main_website/           # Main website assets
│   ├── onic/                   # ONIC-specific assets
│   ├── stock_images/           # Image library
│   ├── videos/                 # Video files
│   ├── favicon.ico
│   └── sitemap.xml
│
├── staticfiles/                # Collected static files for production (1,930 files, generated by collectstatic)
│
├── logs/                       # Application logs (NOT in git, .gitignore:10)
│   ├── django.log              # General application logs
│   ├── security.log            # Security events only (settings.py:485)
│   └── errors.log              # Error-level logs (settings.py:491)
│
├── scripts/                    # CLI tools & setup scripts (OUT OF SCOPE - not network-accessible)
│   ├── backup_database.py      # Database backup utility (subprocess usage at line 82)
│   ├── quick_setup.py          # Project setup automation (subprocess at lines 21, 24)
│   ├── setup_postgresql.py     # PostgreSQL configuration (subprocess at lines 39, 175)
│   └── setup_db.py             # Database initialization (subprocess at line 79)
│
├── .env                        # ⚠️ EXPOSED: Contains SECRET_KEY, DB password, Gmail credentials
├── .env.postgres               # ⚠️ EXPOSED: Duplicate of .env with plaintext secrets
├── .env.production             # ✅ Template only (no actual secrets)
├── manage.py                   # Django management script
├── db.sqlite3                  # Development SQLite database (495 KB)
└── .gitignore                  # Git ignore rules (includes .env, media/, logs/)
```

**Code Organization Conventions:**

1. **Security-First Architecture:**
   - All security infrastructure centralized in `core/` directory for easy auditing
   - Seven dedicated security modules: middleware (2 files), validators, input sanitizer, email validator, secure upload, MFA system
   - Defense-in-depth approach with 18-layer middleware stack applied globally
   - No security logic scattered across individual apps (consistent enforcement)

2. **Django App Structure:**
   - Each functional area is a separate Django app with clear boundaries
   - Standard Django naming: `models.py` (data), `views.py` (logic), `urls.py` (routing), `forms.py` (validation), `templates/` (presentation)
   - Admin configuration in `admin.py` for each app (customized Django admin panels)
   - Apps are self-contained but share global security middleware

3. **Authentication Separation:**
   - Dedicated `authentication/` app for all auth flows (login, signup, password reset, email verification)
   - Separate `Users/` app for custom user model (extends AbstractUser)
   - Isolated `admin_mfa/` app for admin-specific MFA (hashed OTP implementation)
   - Clear separation of concerns: authentication logic, user data model, and admin protection

4. **Template Organization:**
   - Each app has its own `templates/` subdirectory following Django's template namespacing
   - Template inheritance from base templates (reduces duplication)
   - Context-aware XSS escaping enabled by default in all templates
   - Two instances of `|safe` filter found (terms_conditions/detail.html:22, about/detail.html:22) for admin-controlled content

5. **Static File Management:**
   - Development static files in `static/` (version-controlled)
   - Collected production static files in `staticfiles/` (generated, not in git)
   - WhiteNoise serves static files with compression and caching (settings.py:237)
   - Assets organized by module (main_website, onic, assets, documents)

6. **Build & Deployment Tools:**
   - **No CI/CD pipeline detected** - no `.github/workflows/`, `.gitlab-ci.yml`, Jenkinsfile
   - **No containerization** - no `Dockerfile`, `docker-compose.yml`, Kubernetes manifests
   - **No infrastructure as code** - no Terraform, CloudFormation, Pulumi configurations
   - Manual deployment process documented in `DEPLOYMENT_GUIDE.md` (not analyzed)
   - Setup scripts in `scripts/` directory (out of scope - CLI tools)

7. **Testing Infrastructure:**
   - Django test framework available (`django.test.TestCase`)
   - No test files found in search (no `test_*.py` or `tests/` directories visible)
   - **Recommendation:** Implement comprehensive test suite for security-critical code

8. **Code Generation & Conventions:**
   - Standard Django conventions followed throughout
   - Model names use PascalCase (MembershipApplication, PasswordResetOTP)
   - View function names use snake_case (login_view, verify_otp_view)
   - URL patterns use kebab-case (/auth/forgot-password/, /ref-2026-registration/)
   - Consistent use of Django's class-based views and function-based views where appropriate

**Discoverability of Security-Relevant Components:**

The codebase structure makes security components **highly discoverable** through centralized organization:

✅ **Easy to Locate:**
- All security middleware in `core/` directory with descriptive filenames
- Security validators grouped in single file (`core/security_validators.py`)
- Authentication logic isolated in dedicated `authentication/` app
- MFA implementation in separate `admin_mfa/` app
- Logging configuration centralized in `core/settings.py:445-526`

✅ **Clear Naming Conventions:**
- Files named by purpose: `security_validators.py`, `secure_file_upload.py`, `input_sanitizer.py`
- Middleware classes follow naming pattern: `*SecurityMiddleware`, `*ProtectionMiddleware`
- Protection classes named by attack type: `SSRFProtection`, `IDORProtection`, `OpenRedirectProtection`

❌ **Potential Confusion:**
- Two rate limiting middleware implementations (duplicate functionality in `core/security_middleware.py` and `core/advanced_security_middleware.py`)
- Duplicate session cookie settings in `settings.py` (lines 251-256 and 353-356 with different values)
- No `requirements.txt` makes dependency discovery difficult

**Impact on Security Assessment:**

The well-organized structure with centralized security infrastructure significantly **benefits penetration testing**:
1. **Attack Surface Mapping:** URL patterns clearly defined in each app's `urls.py` (easy to enumerate endpoints)
2. **Input Validation Review:** All sanitization logic in `core/input_sanitizer.py` (single point of review)
3. **Authentication Testing:** All auth flows in `authentication/views.py` (clear testing targets)
4. **Authorization Testing:** Admin access control in `admin_mfa/middleware.py` (explicit enforcement point)
5. **Vulnerability Research:** Security middleware provides clear defense patterns to test for bypasses

The codebase demonstrates **mature Django development practices** with security as a first-class concern, evidenced by the extensive custom security infrastructure built on top of Django's solid foundation.

---

## 8. Critical File Paths

### Configuration Files
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Central configuration (database, sessions, security, logging)
- `C:/Users/dell/Desktop/IC-/main/core/urls.py` - Root URL routing (line 32: custom admin URL)
- `C:/Users/dell/Desktop/IC-/main/core/wsgi.py` - WSGI application entry point
- `C:/Users/dell/Desktop/IC-/main/.env` - ⚠️ **EXPOSED SECRETS** (SECRET_KEY, DB password)
- `C:/Users/dell/Desktop/IC-/main/.env.postgres` - ⚠️ **EXPOSED SECRETS** (duplicate)
- `C:/Users/dell/Desktop/IC-/main/.env.production` - Production template (safe)
- `C:/Users/dell/Desktop/IC-/main/.gitignore` - Git ignore rules

### Authentication & Authorization
- `C:/Users/dell/Desktop/IC-/main/authentication/views.py` - Login (103-147), signup (150-250), password reset (253-406)
- `C:/Users/dell/Desktop/IC-/main/authentication/models.py` - LoginAttempt, PasswordResetOTP, EmailVerification
- `C:/Users/dell/Desktop/IC-/main/authentication/email_utils.py` - Email sending (verification, password reset)
- `C:/Users/dell/Desktop/IC-/main/Users/models.py` - Custom USER model (extends AbstractUser)
- `C:/Users/dell/Desktop/IC-/main/admin_mfa/models.py` - AdminOTP (SHA-256 hashed), MFALoginAttempt
- `C:/Users/dell/Desktop/IC-/main/admin_mfa/views.py` - MFA verification (47-197)
- `C:/Users/dell/Desktop/IC-/main/admin_mfa/middleware.py` - MFA enforcement (24-60)

### API & Routing
- `C:/Users/dell/Desktop/IC-/main/app/urls.py` - Main application routing
- `C:/Users/dell/Desktop/IC-/main/app/views.py` - Contact form (405-469), membership (188-283), referral validation (65-173)
- `C:/Users/dell/Desktop/IC-/main/authentication/urls.py` - Auth routing
- `C:/Users/dell/Desktop/IC-/main/platforms/urls.py` - Platform routing (includes REF registration)
- `C:/Users/dell/Desktop/IC-/main/platforms/views.py` - REF registration (77-120)
- `C:/Users/dell/Desktop/IC-/main/api/views.py` - Limited API endpoints (informational pages)

### Data Models & DB Interaction
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Database configuration (lines 178-203)
- `C:/Users/dell/Desktop/IC-/main/app/models.py` - Contact, MembershipApplication, ReferralCode (SHA-256 hashed)
- `C:/Users/dell/Desktop/IC-/main/platforms/models.py` - Platform, REFSummit, REFRegistration
- `C:/Users/dell/Desktop/IC-/main/Users/models.py` - USER model with custom fields
- `C:/Users/dell/Desktop/IC-/main/authentication/models.py` - Auth-related models
- `C:/Users/dell/Desktop/IC-/main/admin_mfa/models.py` - MFA models
- `C:/Users/dell/Desktop/IC-/main/db.sqlite3` - Development database (495 KB)

### Dependency Manifests
- ⚠️ **MISSING:** No `requirements.txt` file found
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Lists installed apps (lines 88-114)

### Sensitive Data & Secrets Handling
- `C:/Users/dell/Desktop/IC-/main/.env` - ⚠️ **CRITICAL: Exposed secrets**
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Secret loading via python-decouple (line 15)
- `C:/Users/dell/Desktop/IC-/main/app/models.py` - Referral code hashing (line 120: hardcoded salt)
- `C:/Users/dell/Desktop/IC-/main/admin_mfa/models.py` - OTP hashing implementation (lines 14-30)

### Middleware & Input Validation
- `C:/Users/dell/Desktop/IC-/main/core/security_middleware.py` - Rate limiting, security logging, honeypot
- `C:/Users/dell/Desktop/IC-/main/core/advanced_security_middleware.py` - Path traversal, CSRF, security headers
- `C:/Users/dell/Desktop/IC-/main/core/security_validators.py` - SSRF, IDOR, open redirect, XXE protection
- `C:/Users/dell/Desktop/IC-/main/core/input_sanitizer.py` - Text, email, HTML, filename sanitization
- `C:/Users/dell/Desktop/IC-/main/core/email_validator.py` - Email validation, temporary email blocking
- `C:/Users/dell/Desktop/IC-/main/core/secure_file_upload.py` - Magic byte validation for uploads
- `C:/Users/dell/Desktop/IC-/main/core/validators.py` - File validators (extension, size, content)

### Logging & Monitoring
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Logging configuration (lines 445-526)
- `C:/Users/dell/Desktop/IC-/main/logs/django.log` - General application logs
- `C:/Users/dell/Desktop/IC-/main/logs/security.log` - Security events only
- `C:/Users/dell/Desktop/IC-/main/logs/errors.log` - Error-level logs

### Infrastructure & Deployment
- ⚠️ **MISSING:** No Nginx configuration files
- ⚠️ **MISSING:** No Kubernetes Ingress manifests
- ⚠️ **MISSING:** No Dockerfile or docker-compose.yml
- ⚠️ **MISSING:** No CI/CD pipeline configurations
- `C:/Users/dell/Desktop/IC-/main/core/wsgi.py` - WSGI entry point for Gunicorn
- `C:/Users/dell/Desktop/IC-/main/core/settings.py` - Security headers configuration (lines 246-248, 433, 533-583)

---

## 9. XSS Sinks and Render Contexts

Based on comprehensive analysis of the Django web application, **3 XSS-related findings** were identified in network-accessible code. All findings are **LOW SEVERITY** due to admin-controlled content or safe implementation patterns.

### XSS Sink #1: Template Safe Filter on Terms & Conditions Content

**File:** `C:/Users/dell/Desktop/IC-/main/terms_conditions/templates/terms_conditions/detail.html:22`

**Code:**
```django
{{ item.content|safe }}
```

**Render Context:** HTML Body Context

**User Input Source:** Database field `TermsConditions.content` (admin-controlled)

**Network Accessibility:** ✅ YES - Via `/terms-conditions/<slug>/`

**Severity:** LOW

**Analysis:**
This template uses Django's `|safe` filter to render HTML content without escaping. However, investigation of the `TermsConditions` model (`C:/Users/dell/Desktop/IC-/main/terms_conditions/models.py`) reveals that **no `content` field exists** in the model definition - only `title` and `description` fields are present. This suggests either:
1. The template references an outdated field that was removed
2. The field exists via a database migration but is missing from the current model code
3. Template error that would cause AttributeError at runtime

If the `content` field exists but is not in the model code, it would only be writable by Django admin users (requires `is_staff=True` and successful MFA verification), limiting exposure to privileged administrators only. Standard users cannot inject content.

**Recommendation:**
- Verify if `content` field exists in database schema
- If yes, use CKEditor's built-in sanitization or bleach library before saving
- If no, remove `{{ item.content|safe }}` from template to prevent AttributeError

### XSS Sink #2: Template Safe Filter on About Page Content

**File:** `C:/Users/dell/Desktop/IC-/main/about/templates/about/detail.html:22`

**Code:**
```django
{{ item.content|safe }}
```

**Render Context:** HTML Body Context

**User Input Source:** Database field `About.content` (admin-controlled)

**Network Accessibility:** ✅ YES - Via `/about/<slug>/`

**Severity:** LOW

**Analysis:**
Identical issue to Sink #1. The `About` model (`C:/Users/dell/Desktop/IC-/main/about/models.py`) also **does not have a `content` field** defined - only `title` and `description` fields exist. Same scenarios apply: either the template is outdated, the field exists via migration but not in code, or this will cause a runtime error.

If the field exists, content is only editable by admin users with MFA verification, significantly reducing risk. This is not a direct user XSS vulnerability but a stored XSS risk for admin-generated content.

**Recommendation:**
- Same as Sink #1: verify field existence and implement sanitization or remove from template

### XSS Sink #3: JavaScript innerHTML with Gallery Image Title

**File:** `C:/Users/dell/Desktop/IC-/main/static/assets/js/homepage.js:415-423`

**Code:**
```javascript
function openLightbox(imageSrc, title) {
    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox-modal';
    lightbox.innerHTML = `
        <div class="lightbox-content">
            <button class="lightbox-close">&times;</button>
            <img src="${imageSrc}" alt="${title}" class="lightbox-image">
            <div class="lightbox-info">
                <h3>${title}</h3>
            </div>
        </div>
    `;
    document.body.appendChild(lightbox);
    // ... event listeners added
}
```

**Render Context:** JavaScript Context → HTML Body Context (innerHTML)

**User Input Source:** DOM-extracted from `this.querySelector('h3').textContent` at line 120

**Network Accessibility:** ✅ YES - Via gallery pages (events, platforms)

**Severity:** LOW (False Positive)

**Analysis:**
The `title` parameter is inserted directly into HTML via template literals within `innerHTML`. This appears to be an XSS vulnerability, but deeper analysis shows **this is actually SAFE**:

1. **Title Source:** Line 120 shows `const title = this.querySelector('h3').textContent;`
   - `textContent` automatically escapes HTML entities (browser security feature)
   - Even if `<h3>` contains `<script>`, `textContent` returns plain text: `<script>` (literal string)
2. **DOM Origin:** The title comes from existing DOM elements, not direct user input
3. **Backend Control:** Gallery titles populated from Django templates with auto-escaping

**However,** this is a **defense-in-depth concern**: If backend Django templates contain XSS in the `<h3>` tags (e.g., using `|safe` filter), this JavaScript would not add additional escaping. The vulnerability would exist at the template level, not JavaScript level.

**Recommendation (Defense-in-Depth):**
```javascript
// Use textContent instead of innerHTML for title insertion:
const titleElement = document.createElement('h3');
titleElement.textContent = title;  // Always escapes
lightboxInfo.appendChild(titleElement);
```

Or use explicit HTML escaping:
```javascript
function escapeHtml(unsafe) {
    return unsafe
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

lightbox.innerHTML = `
    <div class="lightbox-info">
        <h3>${escapeHtml(title)}</h3>
    </div>
`;
```

### No Other XSS Sinks Found

Comprehensive analysis of the codebase found **NO additional XSS sinks** in the following contexts:

#### ✅ HTML Attribute Context - SAFE
**Searched for:** Event handlers (`onclick`, `onerror`, `onmouseover`, `onload`, `onfocus`), URL attributes (`href`, `src`), style attributes

**Findings:**
- No user-controlled event handler attributes found in templates
- Django templates automatically escape attribute values: `<a href="{{ url }}">` becomes `<a href="&lt;script&gt;">` if `url` contains script
- CSRF token in forms uses Django's `{% csrf_token %}` tag (safe by design)

#### ✅ JavaScript Context - SAFE
**Searched for:** `eval()`, `Function()` constructor, `setTimeout(string)`, `setInterval(string)`

**Findings:**
- Zero `eval()` calls found in JavaScript files (searched `static/**/*.js`)
- One `eval` pattern found in `core/secure_file_upload.py:190` but only as a **DETECTION PATTERN** for malicious uploads (not executed)
  ```python
  b'eval(',  # Detects malicious eval in uploaded files
  ```
- No `Function()` constructor with user input
- No string-based `setTimeout()` or `setInterval()` calls

#### ✅ CSS Context - SAFE
**Searched for:** `element.style` properties, user data in `<style>` tags

**Findings:**
- No dynamic style manipulation with user input
- All CSS in static files or Django templates (no user-controlled styles)

#### ✅ URL Context - SAFE
**Searched for:** `location.href`, `window.open()`, `history.pushState()` with user input

**Findings:**
- No direct assignment to `location.href` with user input
- Redirects use Django's `redirect()` function with OpenRedirectProtection validation
- No `window.open()` with user-controlled URLs

#### ✅ jQuery Sinks - SAFE
**Searched for:** `.html()`, `.append()`, `.prepend()`, `.after()`, `.before()` with user input

**Findings:**
- jQuery used in static JavaScript files
- No dynamic content insertion with user-provided data
- Example from `homepage.js:192-199`: Search results use **hardcoded mock data** only

#### ✅ Template Injection - SAFE
**Searched for:** Dynamic template rendering, `Template().render()`, `from_string()`

**Findings:**
- All templates are static files loaded by Django's template loader
- No dynamic template compilation detected
- `render_to_string()` usage in `authentication/email_utils.py` uses static template files only (safe)

### XSS Protection Mechanisms in Place

✅ **Django Template Auto-Escaping:**
- All variables in Django templates automatically HTML-escaped by default
- `{{ variable }}` → automatically escaped
- `{{ variable|safe }}` → explicitly bypasses escaping (found in 2 locations, admin-controlled)

✅ **Content Security Policy (CSP):**
- **File:** `core/settings.py:533-583`
- Comprehensive CSP with `default-src: 'self'`
- `object-src: 'none'` blocks plugins
- `frame-ancestors: 'none'` prevents clickjacking
- ⚠️ `script-src` and `style-src` allow `'unsafe-inline'` (weakens XSS protection)

✅ **Rich Text Sanitization:**
- **File:** `core/input_sanitizer.py:126-142`
- Uses `bleach` library to sanitize HTML
- Allowed tags: p, br, strong, em, u, a, ul, ol, li, h1-h6 (lines 18-31)
- Strips JavaScript, event handlers, dangerous tags
- Applied to CKEditor content and admin replies

✅ **Security Headers:**
- `X-XSS-Protection: 1; mode=block` (`advanced_security_middleware.py:214`)
- `X-Content-Type-Options: nosniff` (line 211)
- `X-Frame-Options: DENY` (line 208)

### Conclusion

**Total XSS Sinks Found:** 3 (all LOW severity)
- 2 template `|safe` filters on potentially non-existent fields (admin-controlled content)
- 1 JavaScript `innerHTML` usage that is actually safe due to `textContent` extraction

**Risk Assessment:** LOW - No user-exploitable XSS vulnerabilities detected in network-accessible code. All findings require admin privileges or are false positives.

**Recommendation Priority:**
1. **MEDIUM:** Verify existence of `content` fields in `TermsConditions` and `About` models; implement sanitization or remove from templates
2. **LOW:** Refactor JavaScript lightbox to use `textContent` instead of `innerHTML` for defense-in-depth
3. **LOW:** Consider removing `'unsafe-inline'` from CSP by implementing nonces for inline scripts and styles

---

## 10. SSRF Sinks

After conducting a comprehensive SSRF (Server-Side Request Forgery) vulnerability assessment of the Django web application, **ZERO exploitable SSRF sinks** were identified in network-accessible code. The application demonstrates exceptional SSRF security with comprehensive protection mechanisms already implemented.

### Summary of Findings

**Total SSRF Sinks Found:** 0 (zero exploitable)
**Potential SSRF-Adjacent Code:** 1 false positive (reCAPTCHA verification with hardcoded URL)
**Risk Level:** VERY LOW

### Potential SSRF Sink #1: Google reCAPTCHA Verification (FALSE POSITIVE)

**SSRF Sink Type:** HTTP Client - `requests.post()` with hardcoded Google URL

**File Path:** `C:/Users/dell/Desktop/IC-/main/authentication/views.py:51-80`

**Code Snippet:**
```python
def verify_recaptcha(request):
    """Verify Google reCAPTCHA with SSRF protection"""
    from core.security_validators import SSRFProtection

    recaptcha_response = request.POST.get('g-recaptcha-response')
    if not recaptcha_response:
        return False

    try:
        # SSRF Protection: Verify the reCAPTCHA URL is safe
        recaptcha_url = 'https://www.google.com/recaptcha/api/siteverify'

        if not SSRFProtection.is_safe_url(recaptcha_url):
            logger.error("reCAPTCHA URL failed SSRF validation")
            return False

        response = requests.post(
            recaptcha_url,
            data={
                'secret': settings.RECAPTCHA_PRIVATE_KEY,
                'response': recaptcha_response,
                'remoteip': get_client_ip(request)
            },
            timeout=10
        )
        result = response.json()
        return result.get('success', False)
    except Exception as e:
        logger.error(f"reCAPTCHA verification error: {e}")
        return False
```

**User Input Parameter:** 
- `recaptcha_response` - reCAPTCHA token from `request.POST.get('g-recaptcha-response')`
- `remoteip` - Client IP address derived from `HTTP_X_FORWARDED_FOR` or `REMOTE_ADDR` headers

**Protection Mechanisms:**
1. ✅ **URL is hardcoded** - Destination URL cannot be influenced by users (`https://www.google.com/recaptcha/api/siteverify`)
2. ✅ **SSRF validation applied** - `SSRFProtection.is_safe_url()` validates URL even though it's hardcoded (defense-in-depth)
3. ✅ **Timeout set** - 10-second timeout prevents hanging requests
4. ✅ **POST data only** - User input only goes into POST body, not URL construction
5. ✅ **No URL parameters from user** - reCAPTCHA response token is validated by Google's server

**Network Surface Verification:**
✅ **Network-accessible:** YES - This function is called from:
- Login view (`authentication/views.py:103-113`)
- Signup view (`authentication/views.py:150-169`)
- Forgot password view (`authentication/views.py:253-262`)

All these endpoints are publicly accessible authentication pages.

**Risk Assessment:** **NOT EXPLOITABLE**

This is **NOT a true SSRF vulnerability** because:
1. URL is hardcoded and cannot be manipulated by users
2. Additional SSRF validation provides defense-in-depth
3. User input only affects POST body content (the token), not the destination
4. Google's endpoint expects exactly this format and validates the token

**Classification:** **FALSE POSITIVE** - Included for completeness, but not exploitable.

### Microsoft Graph API HTTP Requests (INTERNAL ONLY - NOT SSRF)

**File:** `C:/Users/dell/Desktop/IC-/main/core/services/microsoft_email.py`

**HTTP Client Usage Locations:**
1. **OAuth Token Acquisition:**
   - Line 113: `requests.post(token_url, data=data, timeout=30)`
   - URL: Constructed from `f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"`
   - User Control: NONE - `tenant_id` from environment variables

2. **Email Sending:**
   - Line 261: `requests.post(send_url, headers=headers, json=message, timeout=30)`
   - URL: `f"{self.GRAPH_API_ENDPOINT}/users/{from_email}/sendMail"`
   - User Control: NONE - `GRAPH_API_ENDPOINT = 'https://graph.microsoft.com/v1.0'` (hardcoded)

3. **Connection Testing:**
   - Line 362: `requests.get(f"{self.GRAPH_API_ENDPOINT}/organization", ...)`
   - URL: Hardcoded Microsoft Graph API endpoint
   - User Control: NONE

**Why Not SSRF:**
- These are **internal service methods** called by the application backend
- URLs are constructed from hardcoded endpoints and environment variables only
- No user input influences destination URLs
- Called from backend email sending logic, not exposed as web endpoints
- **OUT OF SCOPE:** Internal service communication, not network-accessible to external users

### Comprehensive SSRF Protection Implementation

The application has **excellent SSRF protection** mechanisms that prevent any potential SSRF attacks:

#### 1. SSRFProtection Class

**File:** `C:/Users/dell/Desktop/IC-/main/core/security_validators.py:29-177`

**Blocked IP Ranges:**
```python
BLOCKED_IP_RANGES = [
    '127.0.0.0/8',      # Loopback addresses
    '10.0.0.0/8',       # Private network (Class A)
    '172.16.0.0/12',    # Private network (Class B)
    '192.168.0.0/16',   # Private network (Class C)
    '169.254.0.0/16',   # Link-local addresses (AWS metadata)
    '0.0.0.0/8',        # "This" network
    '100.64.0.0/10',    # Shared address space (Carrier-grade NAT)
    '224.0.0.0/4',      # Multicast
    '240.0.0.0/4',      # Reserved
    '::1/128',          # IPv6 loopback
    'fe80::/10',        # IPv6 link-local
    'fc00::/7',         # IPv6 unique local addresses
]
```

**Cloud Metadata IPs:**
```python
CLOUD_METADATA_IPS = [
    '169.254.169.254',   # AWS, Azure, GCP metadata endpoint
    '100.100.100.200',   # Alibaba Cloud metadata
]
```

**Blocked Hostnames:**
- `localhost`, `127.0.0.1`, `0.0.0.0`
- Hex/octal/decimal encoded localhost: `0x7f.0.0.1`, `0177.0.0.1`, `2130706433`
- `metadata`, `instance-data`

**Blocked URL Schemes:**
- `file://`, `gopher://`, `dict://`, `php://`, `jar://`, `tftp://`
- `ldap://`, `ssh://`, `ftp://`, `data://`, `javascript://`

**Protection Features:**
✅ Blocks all private IP ranges (RFC 1918)
✅ Blocks cloud metadata endpoints (AWS, Azure, GCP, Alibaba)
✅ Blocks localhost variations including encoded formats
✅ Blocks dangerous URL schemes beyond HTTP/HTTPS
✅ Validates against protocol-relative URLs (`//evil.com`)

#### 2. OpenRedirectProtection Class

**File:** `C:/Users/dell/Desktop/IC-/main/core/security_validators.py:180-262`

Prevents open redirect attacks that could be chained with SSRF:
```python
@staticmethod
def is_safe_redirect_url(url: str, request=None) -> bool:
    # Blocks dangerous URL schemes (javascript:, data:, file:)
    # Only allows same-domain or whitelisted redirects
    # Blocks protocol-relative URLs (//evil.com)
    # Validates against allowed redirect domains list
```

**Whitelisted Domains:**
- **File:** `core/settings.py:594-599`
- Only `ichamber.org` and `www.ichamber.org` allowed for redirects

#### 3. AutoSecurityMiddleware

**File:** `C:/Users/dell/Desktop/IC-/main/core/advanced_security_middleware.py:24-153`

Automatically checks URL parameters in all requests:
```python
URL_PARAMETERS = [
    'url', 'redirect', 'next', 'return', 'returnTo', 'redirect_url',
    'redirect_uri', 'continue', 'destination', 'goto', 'target',
    'callback', 'success_url', 'failure_url', 'cancel_url'
]
```

Any request containing these parameters triggers validation and logging.

### Comprehensive SSRF Sink Analysis (All Categories)

#### ✅ 1. HTTP(S) Clients - SAFE
**Searched for:** `requests.get()`, `requests.post()`, `urllib.request`, `httpx`, `aiohttp`

**Found:** 2 files with `requests` usage
- ✅ `authentication/views.py:51-80` - reCAPTCHA verification (hardcoded URL, SSRF-protected)
- ✅ `core/services/microsoft_email.py` - Microsoft Graph API (internal service, hardcoded URLs)

**Result:** No user-controllable HTTP requests

#### ✅ 2. Raw Sockets & Connect APIs - SAFE
**Searched for:** `socket.connect()`, `socket.create_connection()`

**Found:** None

**Result:** No raw socket operations that could be exploited for SSRF

#### ✅ 3. URL Openers & File Includes - SAFE
**Searched for:** `urlopen()`, `urlretrieve()`, `open()` with URLs, `file_get_contents`

**Found:** None

**Result:** No URL-based file operations

#### ✅ 4. Redirect & "Next URL" Handlers - SAFE
**Searched for:** `redirect()`, `next` parameter, `return_url` parameter

**Found:** 210 files with redirect/next/callback references

**Analysis:** 
- All redirects use Django's `redirect()` function
- Redirect destinations are internal paths or validated URLs
- `OpenRedirectProtection` class validates all redirect URLs
- No user-controlled redirects without validation

**Result:** Redirects are safe, SSRF protection applied

#### ✅ 5. Headless Browsers & Render Engines - SAFE
**Searched for:** Puppeteer, Playwright, Selenium, WeasyPrint, wkhtmltopdf

**Found:** None

**Result:** No headless browser usage that could enable SSRF

#### ✅ 6. Media Processors - SAFE
**Searched for:** PIL/Pillow with URL support, OpenCV, imageio, FFmpeg

**Found:** PIL usage in `core/secure_file_upload.py`

**Analysis:** 
- Only processes **uploaded files** (local filesystem), not URLs
- File validation: `PIL.Image.open()` on local file path only
- No URL loading capability used

**Result:** No URL-based media processing

#### ✅ 7. Link Preview & Unfurlers - SAFE
**Searched for:** URL metadata fetchers, oEmbed, link preview generators

**Found:** None

**Result:** No link preview functionality that could be exploited

#### ✅ 8. Webhook Testers & Callback Verifiers - SAFE
**Searched for:** Webhook endpoints, callback URLs, "test webhook" functionality

**Found:** None

**Result:** No webhook testing features

#### ✅ 9. SSO/OIDC Discovery & JWKS Fetchers - SAFE
**Searched for:** OAuth, OIDC, SAML, JWKS, `.well-known/openid-configuration`

**Found:** Microsoft Graph OAuth in `core/services/microsoft_email.py`

**Analysis:** 
- OAuth used for **internal email sending only** (not user authentication)
- Token endpoint URL: `https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token` (hardcoded)
- Tenant ID from environment variables (not user-controllable)

**Result:** No user-controlled OAuth/OIDC discovery endpoints

#### ✅ 10. Importers & Data Loaders - SAFE
**Searched for:** "Import from URL", CSV/JSON loaders with URL support, RSS/Atom parsers

**Found:** None

**Result:** No URL-based import functionality

#### ✅ 11. Monitoring & Health Check Frameworks - SAFE
**Searched for:** URL pingers, uptime checkers, health check endpoints

**Found:** None

**Result:** No URL monitoring features

#### ✅ 12. Cloud Metadata Helpers - PROTECTED
**Searched for:** AWS/GCP/Azure metadata access, `169.254.169.254`

**Found:** Metadata IPs in **blocklist** (`core/security_validators.py:59-63`)

**Analysis:** 
- Application **explicitly blocks** metadata endpoints
- Cloud metadata IPs hardcoded in SSRF protection class
- Any attempt to access metadata endpoints is prevented

**Result:** No cloud metadata access (explicitly protected against)

### URL Fields in Database Models (Not SSRF Risks)

The following URLField entries exist in models but **do not create SSRF vulnerabilities**:

| Model | Field | File | Purpose | Risk Level |
|-------|-------|------|---------|------------|
| MembershipApplication | `contact_linkedin` | `app/models.py:340` | LinkedIn profile URL | NONE - Stored only, never fetched |
| MembershipApplication | `org_website` | `app/models.py:347` | Organization website | NONE - Display only |
| MediaItem | `video_url` | `media_center/models.py:21` | Video embed URL | NONE - Rendered in iframe, not fetched |
| NewsArticle | `external_url` | `media_center/models.py:27` | External article link | NONE - Hyperlink only |
| GovernanceMember | `linkedin_url` | `governance/models.py:24` | LinkedIn profile | NONE - Display only |
| GovernanceMember | `twitter_url` | `governance/models.py:25` | Twitter profile | NONE - Display only |
| Platform | `website_url` | `platforms/models.py:38` | Platform website | NONE - Display only |
| Event | `meeting_link` | `events/models.py:31` | Virtual meeting link | NONE - Display only |
| Center | `website` | `centers/models.py:18` | Center website | NONE - Display only |

**Analysis:** All URLField entries are for **storing** user-provided URLs for display purposes only. These URLs are:
- Rendered as `<a href="{{ url }}">` links in Django templates
- Never passed to `requests.get()`, `urllib.urlopen()`, or similar server-side fetching functions
- Never used to construct server-side HTTP requests

**Result:** No SSRF risk from URL fields

### File Upload Handling (Not SSRF)

**File Upload Endpoint:** `POST /join/` (`app/views.py:188-283`)

**Security:**
- ✅ Uses `SecureFileUploadValidator` (`core/secure_file_upload.py`)
- ✅ Validates magic bytes (not just extensions)
- ✅ Checks for malicious signatures (MZ, ELF, PHP tags, script tags)
- ✅ File size limits enforced (10MB max)
- ✅ **No URL-based file loading** - only accepts uploaded files via `request.FILES`

**Result:** File uploads are secure, no SSRF risk

### Conclusion

**Final Assessment:** **NO SSRF SINKS FOUND IN NETWORK-ACCESSIBLE CODE**

### Why This Application is SSRF-Resistant

1. **No User-Controlled URLs:** The application does not accept user input for destination URLs in HTTP requests
2. **Comprehensive Protection Classes:** `SSRFProtection`, `OpenRedirectProtection` already implemented with extensive blocklists
3. **Middleware Protection:** `AutoSecurityMiddleware` automatically checks all URL parameters in every request
4. **Hardcoded Service Endpoints:** All external services (Microsoft Graph, Google reCAPTCHA) use hardcoded URLs
5. **No Dangerous Features:** No webhook testers, link unfurlers, PDF generators from URLs, or import-from-URL functionality
6. **Defense-in-Depth:** Even internal services (email) are protected with SSRF validation

### Security Posture Rating: EXCELLENT

This Django application demonstrates **exceptional security practices** regarding SSRF prevention:
- ✅ Multi-layer defense with SSRF validation, middleware scanning, and input sanitization
- ✅ Comprehensive blocklists for private IPs, cloud metadata, and dangerous schemes
- ✅ No user-controllable HTTP client destinations anywhere in the codebase
- ✅ Automatic middleware scanning for dangerous URL parameters
- ✅ Proper input sanitization throughout

### Recommendations

1. **Continue Current Practices:** Maintain the existing SSRF protection mechanisms
2. **Future Development:** If adding features that fetch external URLs (webhooks, link previews, PDF generation), ensure `SSRFProtection.validate_url()` is always called
3. **Monitoring:** Log attempts to access URL parameters listed in `AutoSecurityMiddleware.URL_PARAMETERS` for security monitoring
4. **Code Review:** Any new code using `requests`, `urllib`, or `httpx` should be reviewed for SSRF risks before deployment

### Final Verdict

**No SSRF sinks found in network-accessible code.**

The application is exceptionally well-protected against SSRF attacks with comprehensive validation and filtering mechanisms already in place. The security architecture demonstrates mature understanding of SSRF attack vectors and implements defense-in-depth protection at multiple layers (validators, middleware, input sanitization).



## Authenticated Scans

### SCHEMATHESIS
Status: skipped
Tool not available

---
Report generated at: 2026-01-13T11:25:44.487Z