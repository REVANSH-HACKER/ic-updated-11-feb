# 🚀 Quick Start: PostgreSQL Setup

## What You Get

After setup, you'll have a **fully functional admin panel** that shows:

✅ **All Users** - Every person who signed up
✅ **Contact Queries** - Every message sent through contact form
✅ **REF 2026 Registrations** - All event registrations with payment status
✅ **Membership Applications** - All "Join" form submissions
✅ **Newsletter Subscribers** - Email list
✅ **Real-time Updates** - Database updates instantly when forms are submitted

---

## 2-Minute Setup (Automatic)

```bash
# Replace YOUR_PASSWORD with your PostgreSQL password
python setup_postgresql.py --password YOUR_PASSWORD
```

**That's it!** The script will:
1. Create database
2. Update settings
3. Run migrations
4. Create admin account

---

## 2-Minute Setup (Manual)

If you prefer step-by-step:

### 1. Create Database
```bash
python create_pg_database.py YOUR_PASSWORD
```

### 2. Update .env File
Edit `.env` file:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/india_chamber
```

### 3. Run Migrations
```bash
python manage.py migrate
```

### 4. Create Admin User
```bash
python manage.py createsuperuser
```

### 5. Start Server
```bash
python manage.py runserver
```

### 6. Open Admin Panel
```
http://127.0.0.1:8000/admin/
```

---

## What You'll See in Admin Panel

### 📋 App Section
- **Contact Queries** - All contact form submissions
  - Full name, email, phone, organization
  - Subject and message
  - Admin reply feature
  - Status tracking (pending/resolved)

- **Membership Applications** - All join requests
  - Contact details
  - Organization info
  - Membership tier selected
  - Approval workflow
  - Payment tracking

### 🏛️ Platforms Section
- **REF Registrations** - Event attendees
  - Full name, email, phone, country
  - Organization and position
  - **Payment mode** (bank transfer, credit card, PayPal, etc.)
  - **Payment status** (paid/pending)
  - Accommodation needs
  - Dietary requirements

- **REF Summits** - Event information
  - Summit details
  - Registration status

- **Platforms** - Strategic platforms (IIH, IHD, REF)
  - Platform details
  - Features

### 👥 Users Section
- **Users** - All registered users
  - Username, email, name
  - Organization, position
  - Country, phone
  - Email/phone verification status
  - Last login time

### 📧 Newsletter Section
- **Newsletter Subscribers**
  - Email, name, organization
  - Subscription status
  - Country

- **Newsletters**
  - Sent newsletters
  - Recipients count

---

## Admin Panel Features

### Search & Filter
- Search by name, email, organization
- Filter by status, date, country, payment mode
- Sort by any column

### Export Data
- Export to Excel/CSV
- Generate reports

### Bulk Actions
- Update multiple records
- Bulk approve/reject
- Mass email

### Real-time Tracking
- See new submissions instantly
- Track user activity
- Monitor payment status

---

## Common Queries

### How many people registered for REF 2026?
Go to: **Platforms → REF Registrations**
- Total count shown at top
- Filter by summit year

### Who paid for REF 2026?
Go to: **Platforms → REF Registrations**
- Look at "Payment done" column
- Filter by payment mode

### How many pending contact queries?
Go to: **App → Contact Queries**
- Filter by status: "Pending"

### How many membership applications?
Go to: **App → Membership Applications**
- Total shown at top
- Filter by status

### Who signed up today?
Go to: **Users → Users**
- Filter by "Date joined"

---

## Troubleshooting

### Password Error?
```
psycopg2.OperationalError: password authentication failed
```
**Fix:** Check PASSWORD in `.env` matches your PostgreSQL password

### Database Doesn't Exist?
```
database "india_chamber" does not exist
```
**Fix:** Run `python create_pg_database.py YOUR_PASSWORD` first

### Can't Connect?
**Fix:** Make sure PostgreSQL is running:
```bash
netstat -an | findstr ":5432"
```
Should show "LISTENING"

---

## Support Files

📄 **POSTGRESQL_SETUP_GUIDE.md** - Detailed documentation
📄 **create_pg_database.py** - Database creation script
📄 **setup_postgresql.py** - Automated setup script

---

## 🎯 That's It!

After setup, you can:
- View all users
- See all contact messages
- Track REF registrations & payments
- Manage membership applications
- Export any data to Excel
- Reply to contact queries from admin panel
- Approve/reject memberships

**Everything in one beautiful interface at: http://127.0.0.1:8000/admin/**
