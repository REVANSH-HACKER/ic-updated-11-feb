# PostgreSQL Setup Guide for India Chamber Project

## 📊 Database Models Overview

Your India Chamber project tracks the following data:

### 1. **Users (Users_user table)**
- Custom user model extending Django's AbstractUser
- **Data tracked:**
  - User authentication (username, password, email)
  - Profile information (profile_pic, mobile, country, organization, position)
  - Verification status (email_verified, phone_verified)
  - Area of interest
  - Address

### 2. **Contact Queries (app_contact table)**
- All contact form submissions from website
- **Data tracked:**
  - Contact details (full_name, email, phone, organization)
  - Message (subject, message)
  - Admin response (status, admin_reply, replied_at, replied_by)
  - Timestamps (created_at, updated_at)

### 3. **Membership Applications (app_membershipapplication table)**
- All membership join form submissions
- **Data tracked:**
  - Contact information (name, title, email, phone, LinkedIn)
  - Organization details (name, industry, size, turnover, website, description)
  - Membership details (tier, price, category)
  - Preferences (interests, motivation, contribution)
  - Status tracking (pending, approved, rejected, payment_pending, active)
  - Admin review (reviewed_by, reviewed_at, admin_notes)

### 4. **REF Summit Registrations (platforms_refregistration table)**
- Rural Economic Forum event registrations
- **Data tracked:**
  - Participant details (full_name, email, phone, country)
  - Professional info (organization, position, area_of_interest)
  - Event requirements (dietary_requirements, accommodation_needed)
  - **Payment tracking** (payment_mode, payment_done, payment_notes)
  - Summit reference (which REF summit they registered for)

### 5. **Newsletter Subscribers (newsletter_newslettersubscriber table)**
- Email newsletter subscriptions
- **Data tracked:**
  - Subscriber details (email, first_name, last_name, organization, country)
  - Status (is_active, confirmed)
  - Subscription date

### 6. **FAQs (app_faq table)**
- Frequently Asked Questions
- **Data tracked:**
  - Question and answer
  - Answered by (admin user)

### 7. **Platforms (platforms_platform table)**
- Strategic platforms (Brand India, Innovation, IIH, IHD, REF, etc.)
- **Data tracked:**
  - Platform details (name, slug, platform_type, description)
  - Media (featured_image, logo)
  - Contact (website_url, contact_email)

### 8. **REF Summits (platforms_refsummit table)**
- Rural Economic Forum summit information
- **Data tracked:**
  - Summit details (title, year, dates, venue)
  - Registration status (registration_open, registration_deadline)

---

## 🚀 Step-by-Step Setup Instructions

### Step 1: Create PostgreSQL Database

You've already installed PostgreSQL 17. Now create the database:

```bash
# Run this command with YOUR PostgreSQL password
python create_pg_database.py YOUR_PASSWORD_HERE
```

**Example:**
```bash
python create_pg_database.py admin123
```

### Step 2: Update .env File

Open `.env` file and update the PostgreSQL connection:

```env
# Replace PASSWORD_HERE with your actual PostgreSQL password
DATABASE_URL=postgresql://postgres:PASSWORD_HERE@localhost:5432/india_chamber
```

**Example:**
```env
DATABASE_URL=postgresql://postgres:admin123@localhost:5432/india_chamber
```

### Step 3: Run Migrations

Create all tables in PostgreSQL:

```bash
python manage.py migrate
```

This will create all tables:
- Users_user (15+ fields)
- app_contact (12 fields)
- app_membershipapplication (30+ fields)
- platforms_refregistration (14 fields with payment tracking)
- newsletter_newslettersubscriber (10 fields)
- app_faq
- platforms_platform
- platforms_refsummit
- And 50+ other Django system tables

### Step 4: Create Superuser

Create admin account to access admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to set:
- Username
- Email
- Password

### Step 5: Migrate Existing SQLite Data (Optional)

If you have existing data in SQLite and want to move to PostgreSQL:

```bash
# Export data from SQLite
python manage.py dumpdata --natural-foreign --natural-primary --exclude=contenttypes --exclude=auth.Permission > data_backup.json

# Update .env to use PostgreSQL
# Then import data
python manage.py loaddata data_backup.json
```

### Step 6: Start Development Server

```bash
python manage.py runserver
```

### Step 7: Access Admin Panel

Open browser and go to:
```
http://127.0.0.1:8000/admin/
```

Login with your superuser credentials.

---

## 📱 Admin Panel Features

### Available Admin Sections:

1. **Authentication and Authorization**
   - Groups
   - Users (Custom USER model with extended fields)

2. **App (Main Application)**
   - **Contact Queries** - View all contact form submissions, reply to users
   - **Membership Applications** - Manage join requests, approve/reject
   - **FAQs** - Manage frequently asked questions

3. **Platforms**
   - **Platforms** - Manage strategic platforms (IIH, IHD, REF, etc.)
   - **Platform Features** - Manage features for each platform
   - **REF Summits** - Manage summit information
   - **REF Registrations** - View all event registrations with payment tracking

4. **Newsletter**
   - **Newsletter Subscribers** - Manage email subscribers
   - **Newsletters** - Create and send newsletters
   - **Newsletter Templates** - Manage email templates

5. **Axes** (Security)
   - Access Attempts - Monitor failed login attempts
   - Access Logs - View all access logs

6. **Defender** (Security)
   - Access attempts - Brute force protection logs

---

## 📊 What You Can Track in Admin Panel

### 1. User Management
- Total registered users
- User profiles with org details
- Email/phone verification status
- Last login times

### 2. Contact Queries
- **All contact form submissions**
- Reply to users directly from admin
- Track status (pending, in_progress, resolved)
- Search by name, email, subject

### 3. Membership Applications
- **All join membership requests**
- View organization details
- Approve/reject applications
- Track payment status
- Filter by membership tier/category
- Export to Excel/CSV

### 4. REF 2026 Registrations
- **All event registrations**
- Participant details
- **Payment mode tracking** (bank transfer, credit card, PayPal, etc.)
- **Payment status** (who paid, who didn't)
- Accommodation requirements
- Filter by country, payment status
- Export attendee list

### 5. Newsletter Management
- **All email subscribers**
- Send bulk newsletters
- Track open rates (if configured)
- Manage subscription status

### 6. Real-time Monitoring
- Currently logged-in users (via session data)
- Recent activities
- Failed login attempts

---

## 🔍 Database Queries You Can Run

### Check Total Users:
```sql
SELECT COUNT(*) FROM "Users_user";
```

### Check Contact Queries by Status:
```sql
SELECT status, COUNT(*) FROM app_contact GROUP BY status;
```

### Check REF Registrations with Payment:
```sql
SELECT full_name, email, payment_mode, payment_done, created_at
FROM platforms_refregistration
WHERE summit_id = (SELECT id FROM platforms_refsummit WHERE year = 2026)
ORDER BY created_at DESC;
```

### Check Membership Applications by Status:
```sql
SELECT status, COUNT(*) FROM app_membershipapplication GROUP BY status;
```

### Check Newsletter Subscribers:
```sql
SELECT COUNT(*) FROM newsletter_newslettersubscriber WHERE is_active = true;
```

---

## 🎯 Key Features for Your Requirements

✅ **User Tracking**: All registered users with full profile details
✅ **Contact Queries**: Every contact form submission with admin replies
✅ **REF Registrations**: Complete attendee list with payment tracking
✅ **Membership Applications**: All join requests with approval workflow
✅ **Newsletter Subscribers**: Email list management
✅ **Real-time Updates**: Database updates immediately when forms are submitted
✅ **Visual Admin Panel**: Django admin provides tables, filters, search
✅ **Export Capability**: Export any data to Excel/CSV
✅ **Payment Tracking**: Track who paid for REF 2026, payment mode, notes

---

## 🛠️ Troubleshooting

### Database Connection Error:
```
psycopg2.OperationalError: FATAL: password authentication failed
```
**Solution**: Check your PASSWORD in .env file matches PostgreSQL installation password

### Database Doesn't Exist:
```
psycopg2.OperationalError: database "india_chamber" does not exist
```
**Solution**: Run `python create_pg_database.py YOUR_PASSWORD` first

### Permission Denied:
**Solution**: Make sure PostgreSQL service is running:
```bash
# Check if PostgreSQL is running
netstat -an | findstr ":5432"
```

---

## 📞 Next Steps

1. Run `python create_pg_database.py YOUR_PASSWORD`
2. Update `.env` with your PostgreSQL password
3. Run `python manage.py migrate`
4. Run `python manage.py createsuperuser`
5. Run `python manage.py runserver`
6. Go to `http://127.0.0.1:8000/admin/`

**All your data will be visible in beautiful Django admin tables!**

---

## 💾 Database Backup Commands

### Backup PostgreSQL database:
```bash
pg_dump -U postgres -d india_chamber > backup.sql
```

### Restore PostgreSQL database:
```bash
psql -U postgres -d india_chamber < backup.sql
```

### Backup using Django:
```bash
python manage.py dumpdata > full_backup.json
```
