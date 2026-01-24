# India Chamber Email System Documentation

## ✅ System Status: FULLY OPERATIONAL

**Last Tested**: October 18, 2025
**Test Results**: 5/5 email types working perfectly
- ✅ Email Verification (signup)
- ✅ Welcome Email (thank you for signing in)
- ✅ OTP Verification (password reset)
- ✅ Contact Form Thank You (query acknowledgment)
- ✅ Admin Reply to Query

## Quick Start

To get the email system working in any environment:

1. **Add Gmail App Password to Secrets**:
   - Go to Replit Secrets (or create `.env` file locally)
   - Add `EMAIL_HOST_USER` = your Gmail address (e.g., `adlrevansh.official@gmail.com`)
   - Add `EMAIL_HOST_PASSWORD` = your Gmail App Password (NOT regular password)
   - Generate App Password at: https://myaccount.google.com/apppasswords

2. **Restart the server** - Secrets are loaded on startup

3. **Test the system**:
   ```bash
   cd IC-/main
   python test_all_emails.py
   ```

That's it! All 5 email types will work automatically.

## Overview
The India Chamber email system uses **Gmail SMTP** exclusively for all email communications. This ensures reliable email delivery that works in any environment (local development, Replit, production hosting, etc.).

## Important Note: ReplitMail Removed
- **Previous System**: The application previously used ReplitMail with Django SMTP fallback
- **Current System**: Now uses **Gmail SMTP exclusively** for all emails
- **Reason**: ReplitMail only works within the Replit environment and would fail when hosted elsewhere. Gmail SMTP works universally.

## Email Configuration

### Settings (IC-/main/core/settings.py)
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = f'India Chamber <{EMAIL_HOST_USER}>' if EMAIL_HOST_USER else 'noreply@example.com'
SERVER_EMAIL = DEFAULT_FROM_EMAIL
ADMIN_EMAIL = config('ADMIN_EMAIL', default='adlrevansh.official@gmail.com')
```

### Required Environment Variables
The following secrets must be set in your Replit environment (or .env file for local development):

1. **EMAIL_HOST_USER**: Your Gmail address (e.g., `adlrevansh@gmail.com`)
2. **EMAIL_HOST_PASSWORD**: Your Gmail App Password (NOT your regular Gmail password)
   - Generate at: https://myaccount.google.com/apppasswords
   - Requires 2FA enabled on your Gmail account

## Email Functions

All email functions are located in `IC-/main/authentication/email_utils.py`

### 1. Email Verification
**Function**: `send_verification_email(recipient_email, username, verification_link)`

**When Sent**: After user signs up
**Purpose**: Verify user's email address before account activation
**Features**:
- Professional branded HTML template
- 24-hour expiration notice
- Plain text fallback
- India Chamber branding

### 2. Welcome Email
**Function**: `send_welcome_email(recipient_email, username)`

**When Sent**: After user successfully verifies their email
**Purpose**: Welcome new users and guide them on next steps
**Features**:
- Celebration theme with 🎉 emoji
- Quick start guide
- Direct link to explore the platform
- Contact information

### 3. Password Reset OTP
**Function**: `send_otp_email(recipient_email, username, otp_code)`

**When Sent**: User requests password reset
**Purpose**: Send secure OTP code for password reset verification
**Features**:
- 6-digit OTP code
- 10-minute expiration warning
- Security notice
- Contact information for suspicious activity

### 4. REF 2026 Registration Confirmation (User)
**Function**: `send_ref_registration_user_email(recipient_email, user_name, registration_details)`

**When Sent**: User registers for Rural Economic Forum 2026
**Purpose**: Confirm registration receipt
**Features**:
- Registration details summary
- Next steps information
- Contact information

### 5. REF 2026 Registration Notification (Admin)
**Function**: `send_ref_registration_admin_email(admin_email, registration_details)`

**When Sent**: New REF 2026 registration submitted
**Purpose**: Notify admin of new registration
**Features**:
- Complete registration details
- Action required notice
- Clean admin-focused design

### 6. Contact Form Acknowledgment (User)
**Function**: `send_contact_form_user_email(recipient_email, user_name)`

**When Sent**: User submits contact form
**Purpose**: Acknowledge query submission
**Features**:
- Response timeline (24-48 hours)
- Next steps information
- Contact information

### 7. Contact Form Notification (Admin)
**Function**: `send_contact_form_admin_email(admin_email, contact_details)`

**When Sent**: New contact form submission
**Purpose**: Notify admin of new query
**Features**:
- Full contact details
- User's message
- Reply-to header set to user's email
- Action required notice

### 8. Contact Query Reply (Admin to User)
**Function**: `send_contact_reply_email(recipient_email, user_name, original_message, admin_reply, subject)`

**When Sent**: Admin replies to contact query from Django admin panel
**Purpose**: Send admin's response to user's query
**Features**:
- Original message included
- Admin's reply highlighted
- Professional formatting
- Encourages further questions

## Email Flows

### User Registration Flow
1. User signs up → `send_verification_email()` sent
2. User clicks verification link → Email verified
3. After verification → `send_welcome_email()` sent automatically
4. User can now log in

### Password Reset Flow
1. User requests password reset
2. `send_otp_email()` sent with 6-digit code
3. User enters OTP and new password
4. Password updated successfully

### Contact Form Flow
1. User submits contact form
2. `send_contact_form_user_email()` → User acknowledgment
3. `send_contact_form_admin_email()` → Admin notification
4. Admin views query in Django admin (`/admin/app/contact/`)
5. Admin writes reply and saves
6. `send_contact_reply_email()` → Sent automatically to user

### REF Registration Flow
1. User submits REF 2026 registration
2. `send_ref_registration_user_email()` → User confirmation
3. `send_ref_registration_admin_email()` → Admin notification
4. Admin reviews and follows up

## Admin Panel Contact Query Management

### Location
Django Admin → App → Contact Queries
URL: `https://your-domain.com/admin/app/contact/`

### How to Reply to Contact Queries

1. **Access Admin Panel**: Log in to Django admin as superuser
2. **Navigate**: Go to "Contact Queries" section
3. **Select Query**: Click on any pending contact query
4. **View Details**: Review user's query information
5. **Write Reply**: 
   - Scroll to "Admin Response" section
   - Type your reply in the "Admin reply" field
   - Optionally update status to "In Progress" or "Resolved"
6. **Save**: Click "Save"
7. **Automatic Email**: System automatically sends your reply to the user via email

### Features
- **Status Tracking**: Pending, In Progress, Resolved
- **Reply Tracking**: Records who replied and when
- **Email Integration**: Automatic email sending
- **Error Handling**: Shows success/failure message
- **Read-only Fields**: Original query details are protected

## Email Design

All emails feature:
- **Professional Design**: Modern, responsive HTML templates
- **India Chamber Branding**: Logo and color scheme
- **Gradient Backgrounds**: Purple gradient (#667eea to #764ba2)
- **Mobile Responsive**: Works on all devices
- **Plain Text Fallback**: For email clients that don't support HTML
- **Accessibility**: High contrast, readable fonts

## Testing Email System

### Development Testing
1. Ensure `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` are set
2. Check Django logs for email sending confirmation
3. Check recipient's inbox (may be in spam initially)

### Common Issues

**Emails not sending?**
- Check `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` are set correctly
- Verify Gmail App Password (not regular password)
- Check Gmail account has 2FA enabled
- Check Django logs for error messages

**Emails going to spam?**
- First few emails may land in spam - mark as "Not Spam"
- Gmail will learn over time
- Consider setting up SPF/DKIM records (for production)

**"Authentication failed" error?**
- You're using regular Gmail password instead of App Password
- Generate new App Password at: https://myaccount.google.com/apppasswords

## Production Deployment

### Before Deploying
1. ✓ Set `EMAIL_HOST_USER` environment variable
2. ✓ Set `EMAIL_HOST_PASSWORD` environment variable (use App Password)
3. ✓ Set `ADMIN_EMAIL` environment variable
4. ✓ Test email sending in production environment
5. ✓ Configure SPF/DKIM records for better deliverability (optional but recommended)

### Monitoring
- Check Django logs for email sending confirmations
- Monitor bounce rates
- Check spam complaints
- Verify users are receiving emails

## Email Sender Information

All emails are sent from:
- **Sender Name**: India Chamber
- **Sender Email**: Your configured `EMAIL_HOST_USER`
- **Reply-To**: Varies by email type (contact form uses user's email)

## Security Considerations

1. **App Passwords**: Always use Gmail App Passwords, never regular passwords
2. **Environment Variables**: Never commit email credentials to code
3. **2FA Required**: Gmail requires 2FA for App Password generation
4. **Rate Limiting**: Gmail has sending limits (500 emails/day for free accounts)
5. **Spam Prevention**: Follow email best practices to avoid spam filters

## Future Enhancements

Potential improvements:
- Email templates customization via admin panel
- Email scheduling for bulk communications
- Newsletter functionality
- Email analytics and tracking
- Alternative email providers (SendGrid, Mailgun) for higher volume

## Support

For email system issues:
- Check Django logs: Look for email-related errors
- Test connection: Use `python manage.py shell` and try sending test email
- Verify credentials: Double-check environment variables
- Contact support: Email `adlrevansh.official@gmail.com`

---

**Last Updated**: October 18, 2025
**System Status**: ✓ Fully Operational (Gmail SMTP)
**ReplitMail**: ✗ Removed (incompatible with external hosting)
