# 🏛️ India Chamber (IChamber) - Django Web Application

## 📋 Project Overview

**India Chamber** is a comprehensive Django-based web platform for India Chamber organization, featuring:
- User authentication with MFA (Multi-Factor Authentication)
- Admin portal with OTP-based security
- Multiple platforms (REF, IHD, Investor Hub, etc.)
- Content management for events, publications, governance
- Membership applications with reCAPTCHA
- Contact forms and newsletter subscriptions

---

## 📂 Project Structure

```
IC-main/
├── core/                          # Main Django project settings
│   ├── settings.py               # Core configuration
│   ├── urls.py                   # Root URL routing
│   ├── wsgi.py                   # WSGI entry point
│   └── services/
│       └── microsoft_email.py    # Email service
│
├── authentication/                # User login/signup system
│   ├── models.py                 # User, OTP, EmailVerification models
│   ├── views.py                  # Login, signup, password reset
│   └── templates/authentication/ # Login/signup pages
│
├── admin_mfa/                     # Admin 2FA system
│   ├── models.py                 # AdminOTP, AdminMFASettings models
│   ├── middleware.py             # MFA enforcement
│   └── views.py                  # OTP verification
│
├── app/                           # Main application
│   ├── models.py                 # Contact, MembershipApplication
│   ├── views.py                  # Homepage, join, contact views
│   └── templates/app/            # Main pages
│
├── platforms/                     # Platforms app
│   ├── models.py                 # Platform, REFRegistration
│   ├── views.py                  # REF, IHD, Investor Hub pages
│   └── templates/platforms/
│
├── programs/                      # Programs app
│   ├── views.py                  # Entrepreneurship programs
│   └── templates/programs/
│
├── governance/                    # Leadership & governance
│   ├── models.py                 # GovernanceMember model
│   └── templates/governance/
│
├── media_center/                  # News & press releases
│   ├── models.py                 # PressRelease model
│   └── templates/media_center/
│
├── events/                        # Events & gallery
│   ├── models.py                 # Event model
│   └── templates/events/
│
├── publications/                  # Publications & reports
│   ├── models.py                 # Publication model
│   └── templates/publications/
│
├── centers/                       # Global centers (USA, UAE, etc.)
│   ├── models.py                 # Center model
│   └── templates/centers/
│
├── about/                         # About section
│   └── templates/about/
│
├── contact/                       # Contact pages
│   └── templates/contact/
│
├── newsletter/                    # Newsletter subscriptions
│   └── models.py                 # Subscriber model
│
├── static/                        # Static files (CSS, JS, images)
│   └── assets/
│       ├── css/
│       ├── js/
│       └── images/
│
├── staticfiles/                   # Collected static files (auto-generated)
├── media/                         # User uploaded files
├── templates/                     # Global templates
│   ├── base.html
│   └── pages/
│
├── setup/                         # Deployment scripts & docs
│   ├── deploy_aws.sh             # Auto-deployment script
│   ├── create_superuser.py       # Admin user creation
│   ├── verify_deployment.sh      # Post-deployment checks
│   ├── MASTER_GUIDE.md           # Complete deployment guide
│   └── DEPLOYMENT_CHEATSHEET.txt # Quick reference
│
├── .env.production               # Production environment variables
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── manage.py                     # Django management script
├── gunicorn_config.py            # Gunicorn WSGI server config
├── gunicorn.service              # Systemd service file
├── nginx_ichamber.conf           # Nginx configuration
└── deploy_aws.sh                 # Main deployment script
```

---

## 🔍 Common Questions (Developer Team FAQ)

### ❓ **"`.env.example` file kahan hai?"**

**Answer:** `.env.example` file nahi hai, **`.env.production`** hai!

```bash
# Copy this for local development:
cp .env.production .env

# Then edit .env with your local settings
```

**Location:** `C:\Users\dell\Desktop\IC-\main\.env.production`

**Contains:**
- Database credentials
- Secret keys
- reCAPTCHA keys
- Admin URL
- Email configuration

---

### ❓ **"User model kahan hai? `users.models` mil nahi raha!"**

**Answer:** User model **Django's built-in User model** hai!

```python
# Django uses default User model from:
from django.contrib.auth.models import User

# OR custom user with:
from django.contrib.auth import get_user_model
User = get_user_model()
```

**Kahan import karein:**
```python
# Correct imports:
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

# ❌ WRONG (ye file exist nahi karti):
from users.models import User  # NO!
```

**Related Models:**
- `authentication/models.py` - OTP, EmailVerification
- `admin_mfa/models.py` - Admin MFA settings
- `app/models.py` - Contact, MembershipApplication

---

### ❓ **"Database configuration kahan hai?"**

**Answer:** `core/settings.py` mein (line 150+)

```python
# Production uses PostgreSQL:
DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL')
    )
}

# DATABASE_URL format in .env:
# postgresql://username:password@localhost:5432/database_name
```

**Pre-configured credentials:**
```
Database: ichamber_db
Username: ichamber2025
Password: Icham-admin-Nitya
```

---

### ❓ **"Admin panel kahan hai?"**

**Answer:** Custom URL pe hai (security ke liye)

```
URL: http://localhost:8000/icham-sec-portal/
Username: admin
Password: Icham-admin-Nitya
```

**Configuration:**
```python
# In .env.production:
ADMIN_URL=icham-sec-portal

# In core/urls.py:
path(f'{settings.ADMIN_URL}/', admin.site.urls)
```

---

### ❓ **"Static files load nahi ho rahi!"**

**Answer:** Collect static files first:

```bash
python manage.py collectstatic --noinput
```

**Configuration:**
```python
# In settings.py:
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
```

---

### ❓ **"Migration errors aa rahi hain!"**

**Answer:** Fresh migrations run karo:

```bash
# Delete old database (development only):
# Windows:
del db.sqlite3

# Linux/Mac:
rm db.sqlite3

# Run migrations:
python manage.py makemigrations
python manage.py migrate

# Create admin user:
python setup/create_superuser.py
```

---

## 🚀 Local Development Setup

### **1. Prerequisites**

```bash
# Required:
- Python 3.8+
- PostgreSQL 14+ (or SQLite for development)
- Git
```

### **2. Clone & Setup**

```bash
# Clone from GitHub:
git clone https://github.com/REVANSH-HACKER/ic-site.git
cd ic-site

# Create virtual environment:
python -m venv venv

# Activate:
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies:
pip install -r requirements.txt
```

### **3. Environment Configuration**

```bash
# Copy production env file:
cp .env.production .env

# Edit .env for local development:
# Change these lines:
DEBUG=True
PRODUCTION=False
DATABASE_URL=sqlite:///db.sqlite3  # For local development
```

### **4. Database Setup**

```bash
# Run migrations:
python manage.py migrate

# Create superuser:
python manage.py createsuperuser
# OR use automated script:
python setup/create_superuser.py
```

### **5. Run Development Server**

```bash
# Collect static files:
python manage.py collectstatic --noinput

# Start server:
python manage.py runserver

# Access:
# Website: http://127.0.0.1:8000/
# Admin: http://127.0.0.1:8000/icham-sec-portal/
```

---

## 📦 All Django Apps Explained

### **1. `authentication/` - User Authentication**
```python
# Models:
- User (Django default)
- OTP (for password reset)
- EmailVerification (email confirmation)

# Views:
- login, signup, logout
- forgot_password, reset_password
- verify_otp
```

### **2. `admin_mfa/` - Admin Multi-Factor Auth**
```python
# Models:
- AdminOTP (admin login OTP)
- AdminMFASettings (user MFA preferences)
- MFALoginAttempt (audit log)

# Features:
- Mandatory 2FA for all admin users
- OTP via email
- Rate limiting & lockout protection
```

### **3. `app/` - Main Application**
```python
# Models:
- Contact (contact form submissions)
- MembershipApplication (join requests)

# Views:
- home (homepage)
- joinus (membership form)
- contact (contact form)
```

### **4. `platforms/` - Platforms & Events**
```python
# Models:
- Platform (platform definitions)
- REFRegistration (REF summit registrations)

# Key Pages:
- Rural Economic Forum (REF)
- India Health Dialogue (IHD)
- India Investor Hub
- Brand India
- Innovation Platform
```

### **5. `programs/` - Programs**
```python
# Pages:
- Entrepreneurship programs
- Training programs
```

### **6. `governance/` - Leadership**
```python
# Models:
- GovernanceMember (board members)

# Features:
- Leadership profiles
- Board member pages
```

### **7. `media_center/` - News & Media**
```python
# Models:
- PressRelease (press releases)

# Features:
- News articles
- Press releases
```

### **8. `events/` - Events**
```python
# Models:
- Event (event details)

# Features:
- Event listings
- Photo gallery
```

### **9. `publications/` - Publications**
```python
# Models:
- Publication (reports, whitepapers)

# Features:
- Document library
```

### **10. `centers/` - Global Centers**
```python
# Models:
- Center (center information)

# Pages:
- USA Center
- UAE Center
- Singapore, Germany, Russia
```

### **11. `newsletter/` - Newsletter**
```python
# Models:
- Subscriber (email subscriptions)
```

---

## 🔐 Pre-Configured Credentials

### **PostgreSQL Database:**
```
Host: localhost
Port: 5432
Database: ichamber_db
Username: ichamber2025
Password: Icham-admin-Nitya
```

### **Django Admin:**
```
URL: /icham-sec-portal/
Username: admin
Password: Icham-admin-Nitya
```

### **reCAPTCHA (Production):**
```
Site Key: 6LcJx0osAAAAAHAKwSzBlafmFS9HBR2wSq9LwIyA
Domains: ichamber.org, www.ichamber.org
```

---

## 🛠️ Important Commands

### **Development:**
```bash
# Run server:
python manage.py runserver

# Create migrations:
python manage.py makemigrations

# Apply migrations:
python manage.py migrate

# Collect static:
python manage.py collectstatic

# Create superuser:
python manage.py createsuperuser

# Django shell:
python manage.py shell
```

### **Database:**
```bash
# PostgreSQL access:
psql -U ichamber2025 -d ichamber_db

# SQLite access (dev):
sqlite3 db.sqlite3
```

### **Testing:**
```bash
# Run tests:
python manage.py test

# Check deployment:
python manage.py check --deploy
```

---

## 🚀 Production Deployment (AWS EC2)

### **Quick Deployment (Automated):**

```bash
# 1. Upload to EC2 & extract
scp ichamber_deploy.zip ubuntu@YOUR_EC2_IP:/home/ubuntu/
ssh ubuntu@YOUR_EC2_IP
unzip ichamber_deploy.zip -d ichamber
cd ichamber

# 2. Run deployment script (ONE COMMAND!)
chmod +x deploy_aws.sh
./deploy_aws.sh

# Wait 15-20 minutes ☕
# Done! Website live at http://YOUR_EC2_IP
```

### **Manual Deployment:**

See `setup/MASTER_GUIDE.md` for complete step-by-step instructions.

### **Verification:**

```bash
# Run verification script:
./setup/verify_deployment.sh

# Should show:
# ✅ All services running
# ✅ Database connected
# ✅ Static files served
# ✅ Admin accessible
```

---

## 📚 Documentation Files

All documentation in `setup/` folder:

| File | Purpose |
|------|---------|
| `MASTER_GUIDE.md` | Complete deployment guide (Hinglish) |
| `DEPLOYMENT_CHEATSHEET.txt` | Quick reference (one page) |
| `TESTING_SUMMARY.md` | Script testing & validation |
| `deploy_aws.sh` | Automated deployment script |
| `verify_deployment.sh` | Post-deployment checks |
| `create_superuser.py` | Auto admin user creation |

---

## 🐛 Troubleshooting

### **Problem: `ModuleNotFoundError: No module named 'core'`**
```bash
# Solution: Run from project root
cd /path/to/IC-main
python manage.py runserver
```

### **Problem: Static files not loading**
```bash
# Solution:
python manage.py collectstatic --noinput
# Restart server
```

### **Problem: Admin panel 404**
```bash
# Check ADMIN_URL in .env:
ADMIN_URL=icham-sec-portal

# Access at:
http://localhost:8000/icham-sec-portal/
```

### **Problem: Database connection error**
```bash
# Check DATABASE_URL in .env:
DATABASE_URL=postgresql://ichamber2025:Icham-admin-Nitya@localhost:5432/ichamber_db

# Test connection:
psql -U ichamber2025 -d ichamber_db -h localhost
```

### **Problem: Migration errors**
```bash
# Fresh start (dev only):
rm db.sqlite3
python manage.py migrate
python setup/create_superuser.py
```

---

## 📧 Email Configuration Guide

### **Email System Overview**

IChamber uses **Microsoft Graph API** (primary) with Gmail SMTP fallback for sending emails.

### **📨 Email Types Sent:**

1. **User Emails:**
   - Welcome/Signup confirmation
   - Password reset OTP
   - Email verification
   - Membership application confirmation
   - Contact form acknowledgment

2. **Admin/CEO Emails:**
   - New membership application notification
   - Contact form submission alert
   - Admin OTP for 2FA login

3. **System Emails:**
   - Error notifications
   - System alerts

---

### **🔧 Current Configuration (2 Methods)**

#### **Method 1: Microsoft Graph API (Primary - Recommended)**

**Location:** `core/services/microsoft_email.py`

**Configuration in `.env`:**
```bash
# Microsoft 365 / Azure AD Configuration
MS_TENANT_ID=your-tenant-id-here
MS_CLIENT_ID=your-app-client-id
MS_CLIENT_SECRET=your-app-secret

# Email Addresses (Microsoft 365 Mailboxes)
MS_SYSTEM_EMAIL=noreply@ichamber.org
MS_CEO_EMAIL=ceo@ichamber.org
MS_COORDINATOR_EMAIL=coordinator@ichamber.org
MS_SUPPORT_EMAIL=support@ichamber.org
MS_PARTNERS_EMAIL=partners@ichamber.org
MS_EVENTS_EMAIL=events@ichamber.org
```

**How to Setup Azure App Registration:**

1. Go to **Azure Portal** → App Registrations
2. Create **New Registration**:
   - Name: `IChamber Email Service`
   - Supported account types: Single tenant
3. **API Permissions** → Add:
   - `Mail.Send` (Application permission)
   - Grant admin consent
4. **Certificates & Secrets** → New client secret
5. Copy:
   - Tenant ID (from Overview)
   - Client ID (from Overview)
   - Client Secret (from Secrets)
6. Add to `.env` file

**Usage in Code:**
```python
from core.services.microsoft_email import email_service

# Simple email
result = email_service.send_email(
    to='user@example.com',
    subject='Welcome to IChamber',
    body='<h1>Welcome!</h1><p>Thank you for joining.</p>',
    sender_type='system'
)

# From CEO mailbox
result = email_service.send_email(
    to='member@company.com',
    subject='New Membership Application',
    body='<p>New application received...</p>',
    sender_type='ceo'
)

# With attachments
result = email_service.send_email(
    to='user@example.com',
    subject='Your Report',
    body='<p>Please find attached report.</p>',
    sender_type='coordinator',
    attachments=[{
        'name': 'report.pdf',
        'content': base64_content,
        'type': 'application/pdf'
    }]
)
```

---

#### **Method 2: Gmail SMTP (Legacy - Fallback)**

**Location:** `.env.production`

**Configuration:**
```bash
# Gmail SMTP Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

**How to Setup Gmail App Password:**

1. Go to **Google Account** → Security
2. Enable **2-Step Verification**
3. Go to **App Passwords**
4. Generate password for "Mail" app
5. Copy 16-character password
6. Add to `.env` as `EMAIL_HOST_PASSWORD`

**Usage in Code:**
```python
from django.core.mail import send_mail

send_mail(
    subject='Welcome to IChamber',
    message='Thank you for joining!',
    from_email='your-email@gmail.com',
    recipient_list=['user@example.com'],
    fail_silently=False,
)
```

---

### **📂 Where Emails are Sent (Code Locations)**

#### **1. User Signup/Login Emails**
**File:** `authentication/views.py`

```python
# Line ~150: Signup - Welcome Email
send_mail(
    subject='Welcome to India Chamber',
    message=f'Thank you for joining...',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=[user.email],
)

# Line ~250: Forgot Password - OTP Email
send_mail(
    subject='Password Reset OTP - India Chamber',
    message=f'Your OTP is: {otp_code}',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=[user.email],
)
```

**Triggered when:**
- User signs up → Welcome email
- User clicks "Forgot Password" → OTP email

---

#### **2. Membership Application Emails**
**File:** `app/views.py`

```python
# Line ~200: Membership form submission
# Email to User (Thank you)
send_mail(
    subject='Membership Application Received',
    message=f'Dear {name}, Thank you for applying...',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=[contact_email],
)

# Email to CEO/Admin (Notification)
send_mail(
    subject='New Membership Application',
    message=f'New application from {company_name}...',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=['ceo@ichamber.org'],  # Configure this
)
```

**Triggered when:**
- User submits `/join/` membership form
- User receives confirmation
- CEO receives notification

---

#### **3. Contact Form Emails**
**File:** `app/views.py`

```python
# Line ~300: Contact form submission
# Email to User (Acknowledgment)
send_mail(
    subject='We received your message',
    message=f'Thank you for contacting us...',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=[email],
)

# Email to Admin (Notification)
send_mail(
    subject='New Contact Form Submission',
    message=f'From: {name}, Message: {message}',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=['support@ichamber.org'],  # Configure this
)
```

**Triggered when:**
- User submits `/contact/` form
- User receives acknowledgment
- Support team receives notification

---

#### **4. Admin MFA/OTP Emails**
**File:** `admin_mfa/models.py`

```python
# Line ~85: Admin login OTP
from django.core.mail import send_mail

def send_otp_email(user, otp_code):
    send_mail(
        subject='Admin Login OTP - India Chamber',
        message=f'Your OTP: {otp_code}. Valid for 5 minutes.',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
    )
```

**Triggered when:**
- Admin user logs into `/icham-sec-portal/`
- OTP sent to admin's email
- Must enter OTP within 5 minutes

---

### **🔄 How to Switch Email Method**

#### **Currently Using: Gmail SMTP**
To verify:
```bash
# Check .env:
grep EMAIL_BACKEND .env

# Should show:
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
```

#### **Switch to Microsoft Graph API:**

**Step 1: Update `.env`**
```bash
# Add Microsoft credentials:
MS_TENANT_ID=your-tenant-id
MS_CLIENT_ID=your-client-id
MS_CLIENT_SECRET=your-client-secret

MS_SYSTEM_EMAIL=noreply@ichamber.org
MS_CEO_EMAIL=ceo@ichamber.org
```

**Step 2: Update Code (Replace `send_mail`)**

Before (Gmail SMTP):
```python
from django.core.mail import send_mail

send_mail(
    subject='Test',
    message='Hello',
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=['user@example.com'],
)
```

After (Microsoft Graph API):
```python
from core.services.microsoft_email import email_service

email_service.send_email(
    to='user@example.com',
    subject='Test',
    body='<p>Hello</p>',
    sender_type='system'
)
```

**Step 3: Test Connection**
```bash
python manage.py shell

>>> from core.services.microsoft_email import email_service
>>> result = email_service.test_connection()
>>> print(result)
# Should show: {'success': True, 'message': 'Connection successful'}
```

---

### **🧪 Testing Email Locally**

#### **Method 1: Console Backend (No real emails)**
```bash
# In .env (development):
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Emails will print to terminal instead of sending
```

#### **Method 2: Test Gmail SMTP**
```bash
# Run test script:
python test_email_simple.py

# Or Django shell:
python manage.py shell

>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Hello', 'from@gmail.com', ['to@example.com'])
# Should return 1 if successful
```

#### **Method 3: Test Microsoft API**
```bash
python manage.py shell

>>> from core.services.microsoft_email import email_service
>>> result = email_service.send_email(
...     to='test@example.com',
...     subject='Test Email',
...     body='<p>This is a test</p>',
...     sender_type='system'
... )
>>> print(result)
```

---

### **📊 Email Configuration Summary**

| Feature | Gmail SMTP | Microsoft Graph API |
|---------|-----------|---------------------|
| **Setup Complexity** | Easy | Medium (Azure setup) |
| **Sender Email** | Single Gmail | Multiple mailboxes |
| **Daily Limit** | 500 emails/day | Unlimited (O365 license) |
| **Professional** | ❌ Gmail address | ✅ Custom domain |
| **Security** | App password | OAuth 2.0 |
| **Attachments** | ✅ Supported | ✅ Supported |
| **HTML Emails** | ✅ Supported | ✅ Supported |
| **Best For** | Testing/Dev | Production |

---

### **🚨 Common Email Issues**

#### **Problem: Emails not sending**
```bash
# Check logs:
tail -f logs/django.log

# Test email backend:
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test', 'from@gmail.com', ['to@example.com'])
# Check for errors
```

#### **Problem: Gmail "Less secure app" error**
```bash
# Solution: Use App Password, NOT regular password
# 1. Enable 2FA on Gmail
# 2. Generate App Password
# 3. Use 16-character password in .env
```

#### **Problem: Microsoft Graph API 401 Unauthorized**
```bash
# Check:
# 1. Correct Tenant ID, Client ID, Secret
# 2. API Permissions granted (Mail.Send)
# 3. Admin consent given
# 4. Secret not expired (valid for 24 months)
```

#### **Problem: Emails going to spam**
```bash
# Solutions:
# 1. Setup SPF record for domain
# 2. Setup DKIM signing
# 3. Use Microsoft Graph API (better deliverability)
# 4. Don't use Gmail for production
```

---

### **📝 Email Templates Location**

Email templates (if using):
```
templates/
├── emails/
│   ├── welcome.html           # Signup welcome
│   ├── password_reset.html    # Password reset
│   ├── membership_thank_you.html
│   └── admin_notification.html
```

Usage:
```python
from django.template.loader import render_to_string

html_content = render_to_string('emails/welcome.html', {
    'user_name': 'John Doe',
    'company': 'ABC Ltd'
})

email_service.send_email(
    to='user@example.com',
    subject='Welcome',
    body=html_content,
    sender_type='system'
)
```

---

### **✅ Email Configuration Checklist**

**For Local Development:**
- [ ] Copy `.env.production` to `.env`
- [ ] Set `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend` (prints to terminal)
- [ ] Test signup/login flow
- [ ] Check terminal for email output

**For Production (Gmail):**
- [ ] Create Gmail account or use existing
- [ ] Enable 2FA
- [ ] Generate App Password
- [ ] Update `.env`:
  - `EMAIL_HOST_USER=your-email@gmail.com`
  - `EMAIL_HOST_PASSWORD=16-char-app-password`
- [ ] Test sending email
- [ ] Verify emails not going to spam

**For Production (Microsoft - Recommended):**
- [ ] Create Azure App Registration
- [ ] Add Mail.Send permission
- [ ] Grant admin consent
- [ ] Create client secret
- [ ] Configure Microsoft 365 mailboxes
- [ ] Update `.env` with all MS_* variables
- [ ] Test connection: `email_service.test_connection()`
- [ ] Update code to use `email_service.send_email()`

---

## 📞 Support & Contact

- **GitHub:** https://github.com/REVANSH-HACKER/ic-site
- **Issues:** Create issue on GitHub
- **Documentation:** Check `setup/` folder

---

## 🎯 Key Features

✅ User authentication with email verification
✅ Admin MFA (mandatory 2FA)
✅ reCAPTCHA on all forms
✅ Multiple platforms (REF, IHD, Investor Hub)
✅ Content management system
✅ Membership applications
✅ News & media center
✅ Event management
✅ Publication library
✅ Global centers
✅ Newsletter subscriptions
✅ Automated AWS deployment
✅ Security hardening

---

## 📄 License

Proprietary - India Chamber

---

**🎉 Happy Coding!**

For detailed deployment instructions, see `setup/MASTER_GUIDE.md`
