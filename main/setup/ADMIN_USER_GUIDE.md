# India Chamber - Admin User Guide

## 🎯 Quick Start

**Admin Panel URL**: `https://your-domain.com/admin/`

**Login Credentials**:
- **Username**: revansh
- **Email**: adlrevansh.official@gmail.com
- **Password**: revansh (Please change this after first login!)

---

## 📚 Table of Contents

1. [Accessing the Admin Panel](#accessing-the-admin-panel)
2. [Managing Content](#managing-content)
3. [Handling Contact Queries](#handling-contact-queries)
4. [Managing Memberships](#managing-memberships)
5. [Adding New Pages](#adding-new-pages)
6. [Managing Events](#managing-events)
7. [User Management](#user-management)
8. [Security Best Practices](#security-best-practices)

---

## 🔐 Accessing the Admin Panel

1. Navigate to `https://your-domain.com/admin/`
2. Enter username: `revansh`
3. Enter password: `revansh`
4. Click "Log in"

**First-time Login**:
- Change your password immediately
- Go to top-right corner > "Change password"
- Use a strong password (min 8 characters, mix of letters, numbers, symbols)

---

## 📝 Managing Content

### Homepage Content

The homepage uses templates that can be modified through the admin or by editing HTML files:

**Location**: `templates/pages/index.html`

**Sections You Can Edit**:
- Hero banner text
- Featured events
- News and updates
- Call-to-action buttons

### About Section

**Location**: Admin > About

1. Click "About" in sidebar
2. Click "Add About" or edit existing
3. Fill in:
   - Title
   - Description
   - Content (use rich text editor)
4. Save

### News & Media

**Location**: Admin > Media Center

1. Navigate to Media Center
2. Add news articles:
   - Headline
   - Content
   - Featured image
   - Publication date
   - Author
3. Mark as "Published" when ready

---

## 📧 Handling Contact Queries

### Viewing Queries

1. Go to Admin > App > Contact Queries
2. View list of all inquiries
3. Filter by:
   - Status (Pending/In Progress/Resolved)
   - Date received
   - Search by name/email

### Replying to Queries

1. Click on a contact query to open details
2. Read the user's message
3. Scroll to "Admin Response" section
4. Enter your reply in "Admin reply" field
5. Status will automatically update to "Resolved"
6. Click "Save"

**✅ What Happens**:
- Email automatically sent to the user
- Timestamp recorded
- Your username logged as responder
- Status changed to "Resolved"

### Response Templates

**Professional Reply Template**:
```
Dear [Name],

Thank you for contacting India Chamber.

[Your detailed response here]

If you have any further questions, please don't hesitate to reach out.

Best regards,
India Chamber Team
```

---

## 🏢 Managing Membership Applications

### Viewing Applications

1. Go to Admin > App > Membership Applications
2. See all membership requests
3. Filter by:
   - Status (Pending/Approved/Rejected)
   - Membership tier
   - Date submitted

### Reviewing Applications

**Application Details Include**:
- Contact information (name, email, phone)
- Organization details
- Membership tier selected
- Motivation for joining
- Planned contributions

**Review Process**:
1. Open application
2. Review all fields carefully
3. Check organization website and LinkedIn
4. Verify contact information
5. Make decision

### Approving/Rejecting Applications

**To Approve**:
1. Change "Status" dropdown to "Approved"
2. Add notes in "Admin notes" field (optional)
3. Click "Save"
4. Follow up with payment instructions via email

**To Reject**:
1. Change "Status" to "Rejected"
2. Add reason in "Admin notes"
3. Click "Save"
4. Send personalized rejection email if needed

**Payment Pending Status**:
- Use when approved but waiting for payment
- Track payment separately
- Update to "Active Member" when payment received

---

## ➕ Adding New Pages

### Method 1: Using Django Admin (Recommended)

If you have a custom Page model:
1. Go to Admin > Pages
2. Click "Add Page"
3. Fill in:
   - Page title
   - URL slug (e.g., "new-event")
   - Content (use CKEditor for formatting)
   - Meta description (for SEO)
4. Mark as "Published"
5. Save

### Method 2: Adding HTML Templates

For custom pages with specific design:

1. Create HTML file: `templates/app/your-page-name.html`

2. **Template Structure**:
```html
{% extends 'base.html' %}
{% load static %}

{% block title %}Your Page Title{% endblock %}

{% block content %}
<div class="container">
    <h1>Your Page Title</h1>
    <p>Your content here...</p>
</div>
{% endblock %}
```

3. Add URL pattern in `app/urls.py`:
```python
path('your-page-name/', views.your_view_name, name='page_name'),
```

4. Add view in `app/views.py`:
```python
def your_view_name(request):
    return render(request, 'app/your-page-name.html')
```

5. Restart server to see changes

**Time Required**: ~30 minutes for basic page

---

## 📅 Managing Events

### Adding New Event

1. Go to Admin > Events
2. Click "Add Event"
3. Fill in all details:
   - Event name
   - Event type (Conference, Workshop, Summit, etc.)
   - Date and time
   - Venue
   - Description
   - Registration deadline
   - Featured image
4. Set "Registration open" if accepting registrations
5. Save

### Viewing Event Registrations

1. Go to Admin > Events > Event Registrations
2. Filter by event name
3. Export list if needed:
   - Click "Actions" dropdown
   - Select "Export selected"
   - Choose format (Excel, CSV, PDF)
   - Download

### Closing Event Registration

1. Open the event
2. Uncheck "Registration open"
3. Save

---

## 👥 User Management

### Creating New Admin Users

1. Go to Admin > Users
2. Click "Add User"
3. Enter username and password
4. Click "Save and continue editing"
5. Fill in personal info:
   - First name, Last name
   - Email address
   - Staff status (check this for admin access)
   - Superuser status (check for full access)
6. Assign permissions
7. Save

### User Permissions

**Staff Status**: Can access admin panel
**Superuser Status**: Full access to everything
**Custom Permissions**: Grant specific rights only

**Recommended Permissions for Content Editors**:
- Can add/change/delete about entries
- Can add/change/delete events
- Can add/change/delete media center items
- Can view contact queries
- Can reply to contact queries

---

## 🔒 Security Best Practices

### Password Security

✅ **DO**:
- Use strong, unique passwords
- Change password every 90 days
- Use password manager
- Enable 2FA if available

❌ **DON'T**:
- Share admin credentials
- Use simple passwords (123456, password, etc.)
- Write passwords down
- Use same password for multiple sites

### Session Security

- Always log out when finished
- Don't leave admin panel open unattended
- Use private/incognito mode on shared computers
- Clear browser cache after using public computers

### Content Security

- Review all content before publishing
- Don't publish sensitive information
- Verify links before adding them
- Check uploaded images for appropriate content
- Backup data regularly

### Access Control

- Review user list monthly
- Remove inactive users
- Limit superuser accounts
- Use specific permissions instead of superuser when possible

---

## 📊 Reports & Analytics

### Membership Statistics

1. Go to Admin > Membership Applications
2. Use filters to see:
   - Applications per month
   - Approval rate
   - Popular membership tiers
3. Export data for Excel analysis

### Contact Query Analytics

1. Go to Admin > Contact Queries
2. Filter by date range
3. Check response time
4. Track common inquiry types

---

## 🛠️ Common Tasks

### Task: Update Homepage Banner

1. Edit `templates/pages/index.html`
2. Find banner section (usually near top)
3. Update text content
4. Save file
5. Refresh website

### Task: Add Team Member

1. Go to Admin > Governance
2. Click "Add Governance Member"
3. Upload photo (recommended: 400x400px)
4. Fill in name, title, bio
5. Add LinkedIn profile link
6. Save

### Task: Publish News Article

1. Go to Admin > Media Center > News
2. Click "Add News"
3. Write headline and content
4. Upload featured image (recommended: 1200x630px)
5. Set publication date
6. Mark as "Published"
7. Save

### Task: Add FAQ

1. Go to Admin > App > FAQs
2. Click "Add FAQ"
3. Enter question
4. Write detailed answer
5. Save

---

## 📞 Getting Help

### Common Error Messages

**"You don't have permission"**
- You need specific permission for that action
- Contact superuser to grant access

**"Page not found"**
- Check URL is correct
- Ensure item is published
- Clear browser cache

**"This field is required"**
- Fill in all mandatory fields (marked with *)
- Cannot save without required fields

### Technical Support

For technical issues:
- Check error logs: `logs/django.log`
- Test on different browser
- Clear cache and cookies
- Contact development team

---

## 📋 Monthly Checklist

- [ ] Review and respond to all pending contact queries
- [ ] Process membership applications
- [ ] Update news/blog section
- [ ] Check upcoming events
- [ ] Review user access list
- [ ] Backup database
- [ ] Check website for broken links
- [ ] Update content as needed
- [ ] Review analytics

---

## 🎓 Best Practices for Content Management

### Writing Content

- Use clear, professional language
- Break text into short paragraphs
- Use headings and subheadings
- Include relevant images
- Add internal links
- Optimize for SEO

### Image Guidelines

- **Format**: JPG for photos, PNG for graphics
- **Size**: Max 2MB per image
- **Dimensions**:
  - Banner: 1920x1080px
  - Featured images: 1200x630px
  - Thumbnails: 400x300px
  - Profile photos: 400x400px
- **Alt text**: Always add descriptive alt text

### SEO Tips

- Use descriptive page titles (50-60 characters)
- Write unique meta descriptions (150-160 characters)
- Include keywords naturally
- Use heading hierarchy (H1, H2, H3)
- Add alt text to images
- Create descriptive URLs

---

## 🚀 Quick Reference

### Most Used Admin Sections

1. **Contact Queries** - Daily
2. **Membership Applications** - Daily
3. **Events** - Weekly
4. **Media Center/News** - Weekly
5. **Users** - Monthly

### Keyboard Shortcuts

- Save: Ctrl + S (in some browsers)
- Save and continue: Ctrl + Shift + S
- Save and add another: Ctrl + Shift + A
- Cancel: Esc

---

## 📚 Additional Resources

- **Django Admin Documentation**: https://docs.djangoproject.com/en/5.2/ref/contrib/admin/
- **CKEditor Guide**: https://ckeditor.com/docs/
- **Contact Development Team**: adlrevansh.official@gmail.com

---

**Last Updated**: November 7, 2025
**Version**: 1.0

*Keep this guide handy for reference. For any questions not covered here, contact your technical administrator.*
