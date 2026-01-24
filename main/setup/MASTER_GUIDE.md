# 🚀 IChamber AWS Deployment - Complete Master Guide
## Step-by-Step Hinglish Guide - Bilkul Simple!

---

## 📋 PRE-CONFIGURED CREDENTIALS

```
PostgreSQL:
- Database: ichamber_db
- Username: ichamber2025
- Password: Icham-admin-Nitya

Django Admin:
- URL: https://ichamber.org/icham-sec-portal/
- Username: admin
- Password: Icham-admin-Nitya

reCAPTCHA:
- Site Key: 6LcJx0osAAAAAHAKwSzBlafmFS9HBR2wSq9LwIyA
- Domain: ichamber.org, www.ichamber.org
```

**Ye sab already code mein configured hai!**

---

## 📁 DEPLOYMENT FILES - Kaunsi File Kya Karti Hai

### Files in `setup/` Folder:

| File Name | Kab Use Karni Hai | Kya Karti Hai |
|-----------|-------------------|---------------|
| **deploy_aws.sh** | STEP 6 - Automatic deployment | Complete deployment (recommended!) |
| **create_superuser.py** | Automatically runs | Admin user banati hai |
| **.env.production** | Automatically copies | Environment variables |
| **gunicorn_config.py** | Automatically uses | Gunicorn settings |
| **nginx_ichamber.conf** | Automatically configures | Nginx web server |
| **gunicorn.service** | Automatically installs | Linux service |
| **MASTER_GUIDE.md** | Read karo! | Ye guide (Hindi/English) |

### Main Files in Project Root:

| File Name | Kab Use Hoti Hai | Purpose |
|-----------|------------------|---------|
| **ichamber_deploy.zip** | STEP 4 - Upload to EC2 | Complete project ZIP |
| **requirements.txt** | Automatically installs | Python packages |
| **manage.py** | Django commands ke liye | Django management |

### 🎯 Simple Flow Chart:

```
1. AWS Console → Create EC2
2. Upload → ichamber_deploy.zip
3. Extract → All files
4. RUN → deploy_aws.sh (ONE COMMAND!)
   ↓
   Automatically:
   - .env.production → .env (copy)
   - create_superuser.py (runs)
   - gunicorn_config.py (uses)
   - nginx_ichamber.conf (configures)
   - gunicorn.service (installs)
5. Website LIVE! ✅
```

**Tum sirf ek file run karoge:** `deploy_aws.sh`
**Baki sab automatic ho jayega!** 🚀

---

## 🎯 STEP 1: AWS Console Login

### Agar Existing Instance Hai:

1. AWS Console kholo: https://console.aws.amazon.com/
2. Services → EC2
3. Left mein "Instances" pe click
4. Check karo:
   - Instance State: Running (agar stopped hai to start karo)
   - Instance Type: t2.medium ya t2.large
   - Public IPv4 Address note karo

5. Security Groups Check:
   - Instance select karo
   - Neeche "Security" tab
   - "Security Groups" click
   - Check ports:
     ✅ SSH (22) - Your IP
     ✅ HTTP (80) - 0.0.0.0/0
     ✅ HTTPS (443) - 0.0.0.0/0
   - Missing hai to "Edit Inbound Rules" → "Add Rule"

### Agar Naya Instance Banana Hai:

1. EC2 Dashboard → "Launch Instance" (orange button)

2. Instance Settings:
   ```
   Name: ichamber-production
   OS: Ubuntu Server 22.04 LTS
   Architecture: 64-bit (x86)
   Instance Type: t2.medium (minimum) ya t2.large (better)
   ```

3. Key Pair:
   ```
   Existing hai to: Select karo
   Nahi hai to:
   → "Create new key pair"
   → Name: ichamber-key
   → Type: RSA
   → Format: .pem
   → Download hogi - SAVE KARO!
   ```

4. Network Settings:
   ```
   → "Edit" button click
   → Create security group
   ✅ Allow SSH: Anywhere
   ✅ Allow HTTP: Internet
   ✅ Allow HTTPS: Internet
   ```

5. Storage: 30 GB, gp3

6. "Launch instance" → Wait 2-3 min → Public IP copy karo

---

## 🎯 STEP 2: Project ZIP Banao

```powershell
# Windows PowerShell:
cd C:\Users\dell\Desktop\IC-\main

# ZIP banao
Compress-Archive -Path * -DestinationPath ichamber_deploy.zip -Force

# Check
dir ichamber_deploy.zip
```

---

## 🎯 STEP 3: EC2 Connect Karo

### PowerShell Method:

```bash
cd C:\Users\dell\Downloads

# Connect
ssh -i ichamber-key.pem ubuntu@YOUR_EC2_IP

# First time "yes" type karo
# Connected! Prompt: ubuntu@ip-xxx-xxx:~$
```

### PuTTY Method:

```
1. PuTTY kholo
2. Host: ubuntu@YOUR_EC2_IP
3. Port: 22
4. Connection → SSH → Auth → Private key: ichamber-key.ppk
5. "Open" → "Yes"
```

---

## 🎯 STEP 4: Files Upload Karo

### SCP Method:

```powershell
scp -i C:\Users\dell\Downloads\ichamber-key.pem ichamber_deploy.zip ubuntu@YOUR_EC2_IP:/home/ubuntu/
```

### WinSCP Method:

```
1. WinSCP download aur install
2. Protocol: SCP
3. Host: YOUR_EC2_IP, Port: 22, User: ubuntu
4. Private key: ichamber-key.ppk
5. Login → Drag-drop ZIP file
```

---

## 🎯 STEP 5: Extract Files (EC2 Terminal)

```bash
# Check file
ls -lh
# ichamber_deploy.zip dikhna chahiye

# Extract
sudo apt-get update
sudo apt-get install -y unzip
unzip ichamber_deploy.zip -d ichamber

# Check
cd ichamber
ls -la
```

---

## 🎯 STEP 6: DEPLOYMENT - TWO OPTIONS

### ⭐ OPTION A: AUTOMATIC (RECOMMENDED) - One Click Magic!

**Ye file run karo:** `deploy_aws.sh`

**Kab use karo:** Agar tum beginner ho ya quick deployment chahiye

**Kya karega:**
- System update
- PostgreSQL install + database create
- Python environment setup
- Django migrations
- Admin user create (automatic!)
- Nginx + Gunicorn configure
- Firewall setup
- **Everything in 15-20 minutes!**

**Commands:**

```bash
cd /home/ubuntu/ichamber

# Step 1: Make executable
chmod +x deploy_aws.sh

# Step 2: Run script
./deploy_aws.sh

# Step 3: Coffee pi lo! ☕
# Screen pe green messages:
# ✓ Step 1: System Update
# ✓ Step 2: PostgreSQL Setup
# ✓ Step 3: Python Setup
# ... (total 12 steps)
#
# Last mein dikhega:
# 🎉 DEPLOYMENT COMPLETE!
# Admin URL: https://ichamber.org/icham-sec-portal/
# Username: admin
# Password: Icham-admin-Nitya
```

**Agar script successfully run ho gayi:**
→ Skip OPTION B
→ Directly go to STEP 7 (Test Website)

---

### 🔧 OPTION B: MANUAL (FALLBACK) - Step by Step

**Kab use karo:**
- Agar `deploy_aws.sh` script fail ho jaye
- Agar koi specific step mein error aaye
- Agar tum manually control chahte ho

**⚠️ Important:** Agar OPTION A work kar gaya to ye skip karo!

---

## 🎯 STEP 6B: Manual Deployment Steps

### PostgreSQL Setup:

```bash
sudo apt-get install -y postgresql postgresql-contrib

# Database banao
sudo -u postgres psql

# Ye commands type karo:
CREATE DATABASE ichamber_db;
CREATE USER ichamber2025 WITH PASSWORD 'Icham-admin-Nitya';
GRANT ALL PRIVILEGES ON DATABASE ichamber_db TO ichamber2025;
\q

# Test
psql -U ichamber2025 -d ichamber_db -h localhost
# Password: Icham-admin-Nitya
```

**Agar "Peer authentication failed":**

```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf
# Line change karo: local all all peer → md5
# Save: Ctrl+O, Enter, Ctrl+X
sudo systemctl restart postgresql
```

### Python Setup:

```bash
cd /home/ubuntu/ichamber
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### Django Setup:

```bash
cp .env.production .env

# EC2 IP update (replace 13.232.45.67 with YOUR IP)
sed -i 's/YOUR_EC2_IP_HERE/13.232.45.67/' .env

# Django commands
python manage.py collectstatic --noinput
python manage.py migrate

# Admin create
python setup/create_superuser.py
```

### Gunicorn:

```bash
sudo mkdir -p /var/log/gunicorn
sudo chown -R ubuntu:www-data /var/log/gunicorn
sudo cp gunicorn.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gunicorn
sudo systemctl start gunicorn
sudo systemctl status gunicorn
```

### Nginx:

```bash
# Update IP in config
sed -i 's/YOUR_EC2_IP/13.232.45.67/' nginx_ichamber.conf

sudo cp nginx_ichamber.conf /etc/nginx/sites-available/ichamber
sudo ln -sf /etc/nginx/sites-available/ichamber /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
```

### Firewall:

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable
```

---

## 🎯 STEP 8: Test Website

Browser mein type karo:
```
http://YOUR_EC2_IP
```

✅ IChamber homepage dikhna chahiye!

Test pages:
- http://YOUR_EC2_IP/about/
- http://YOUR_EC2_IP/join/
- http://YOUR_EC2_IP/contact/
- http://YOUR_EC2_IP/icham-sec-portal/ (Admin)

Admin Login:
- Username: admin
- Password: Icham-admin-Nitya

---

## 🎯 STEP 9: Domain Setup (GoDaddy)

1. GoDaddy login: https://account.godaddy.com/
2. My Products → Domains → ichamber.org → DNS
3. A Records add/update:

```
Record 1:
Type: A
Name: @
Value: YOUR_EC2_IP
TTL: 600

Record 2:
Type: A
Name: www
Value: YOUR_EC2_IP
TTL: 600
```

4. Save → Wait 5-30 minutes

Test:
```powershell
nslookup ichamber.org
# EC2 IP dikhna chahiye
```

Browser test:
- http://ichamber.org
- http://www.ichamber.org

---

## 🎯 STEP 10: SSL Setup (HTTPS)

```bash
# EC2 terminal mein:
sudo apt-get install -y certbot python3-certbot-nginx

# SSL install
sudo certbot --nginx -d ichamber.org -d www.ichamber.org

# Email enter karo
# Terms: Y
# Share email: N

# Done! Test:
sudo certbot renew --dry-run
```

Browser test:
- https://ichamber.org (🔒 lock icon)
- https://www.ichamber.org

---

## 🎯 STEP 11: Final Testing

### All Pages:
✅ Homepage
✅ About, Platforms, Programs
✅ Contact form (with reCAPTCHA)
✅ Join form (with reCAPTCHA)
✅ Login/Signup (with reCAPTCHA)
✅ Admin panel

### Performance:
```bash
free -h  # Memory
df -h    # Disk
sudo systemctl status gunicorn nginx postgresql
```

---

## 🆘 Common Issues

### Website nahi khul rahi:
```bash
sudo systemctl restart gunicorn nginx
sudo journalctl -u gunicorn -n 100
sudo tail -f /var/log/nginx/error.log
```

### CSS/JS load nahi:
```bash
cd /home/ubuntu/ichamber
source venv/bin/activate
python manage.py collectstatic --noinput
sudo systemctl restart nginx
```

### 502 Bad Gateway:
```bash
sudo systemctl start gunicorn
sudo systemctl status gunicorn
```

### Permissions error:
```bash
sudo chown -R ubuntu:www-data /home/ubuntu/ichamber
sudo chmod -R 755 /home/ubuntu/ichamber
sudo systemctl restart gunicorn nginx
```

---

## 📝 Useful Commands

### Restart after code changes:
```bash
sudo systemctl restart gunicorn nginx
```

### View logs:
```bash
sudo journalctl -u gunicorn -f
sudo tail -f /var/log/nginx/error.log
```

### Database backup:
```bash
pg_dump -U ichamber2025 -h localhost ichamber_db > backup_$(date +%Y%m%d).sql
```

---

## 🎉 DONE!

Website LIVE hai: https://ichamber.org

Credentials yaad rakho:
- Admin: admin / Icham-admin-Nitya
- URL: https://ichamber.org/icham-sec-portal/
- Database: ichamber2025 / Icham-admin-Nitya

---

## 📋 QUICK REFERENCE - File Execution Order

### ✅ Normal Deployment (99% cases):

```
STEP 1: AWS Console
   ↓
STEP 2: Create ichamber_deploy.zip (Windows pe)
   ↓
STEP 3: EC2 Connect via SSH
   ↓
STEP 4: Upload ZIP via SCP/WinSCP
   ↓
STEP 5: Extract ZIP
   ↓
STEP 6: RUN deploy_aws.sh
   ↓
   [Script automatically runs:]
   ├─ .env.production → .env
   ├─ PostgreSQL setup
   ├─ Python venv setup
   ├─ requirements.txt install
   ├─ Django migrations
   ├─ create_superuser.py ← Admin banata hai
   ├─ gunicorn_config.py setup
   ├─ gunicorn.service install
   ├─ nginx_ichamber.conf configure
   └─ Firewall enable
   ↓
STEP 7: Browser test → http://YOUR_EC2_IP
   ↓
STEP 8: Domain configure (GoDaddy)
   ↓
STEP 9: SSL install (certbot)
   ↓
✅ LIVE: https://ichamber.org
```

### 🔧 Agar Script Fail Ho (1% cases):

```
Option B ka use karo:
├─ Manual PostgreSQL setup
├─ Manual Python setup
├─ Manual Django commands
├─ Manual Nginx configure
└─ Each step individually run karo
```

### 📁 Files You Actually Touch:

```
Tomorrow you will only:

1. Create ZIP (tonight):
   → ichamber_deploy.zip

2. Upload (tomorrow):
   → ichamber_deploy.zip to EC2

3. Run ONE command:
   → chmod +x deploy_aws.sh
   → ./deploy_aws.sh

THAT'S IT! Rest is automatic! 🎯
```

### ⚠️ Files You DON'T Touch:

```
These run AUTOMATICALLY:
✗ create_superuser.py (script runs it)
✗ .env.production (script copies it)
✗ gunicorn_config.py (script uses it)
✗ nginx_ichamber.conf (script configures it)
✗ gunicorn.service (script installs it)
✗ requirements.txt (script installs packages)

You DON'T manually run these!
```

### 🎯 Summary in 3 Steps:

```
1. Make ZIP → ichamber_deploy.zip
2. Upload → EC2 via SCP
3. Run → ./deploy_aws.sh

DONE! 🚀
```

**All the best for launch! 🚀**
