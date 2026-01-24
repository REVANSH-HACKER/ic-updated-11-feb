# 🚀 IChamber AWS Deployment Guide
# पूरी Step-by-Step Guide - Complete Beginner Friendly

## ⏰ Timeline: Tonight to Tomorrow 10 AM Launch

---

## 📋 Pre-Deployment Checklist (आज रात करें)

### ✅ 1. SECRET_KEY - DONE ✓
Already generated and configured in `.env.production`

### ✅ 2. reCAPTCHA Keys - DONE ✓
Already configured for ichamber.org and www.ichamber.org:
- Site key: 6LcJx0osAAAAAHAKwSzBlafmFS9HBR2wSq9LwIyA
- Secret key: 6LcJx0osAAAAAP7D1Mafk0ktB7KxHZfvFDz_OqF0

### ✅ 3. ZIP Your Project
Windows में:
```powershell
cd C:\Users\dell\Desktop\IC-\main
Compress-Archive -Path * -DestinationPath ichamber_deploy.zip
```

---

## 🖥️ AWS EC2 Setup (कल सुबह - 30 minutes)

### Step 1: Launch EC2 Instance
1. AWS Console login करें
2. EC2 Dashboard → **Launch Instance**
3. Choose:
   - Name: `ichamber-production`
   - OS: **Ubuntu Server 22.04 LTS** (NOT Amazon Linux!)
   - Instance type: **t2.medium** (minimum) or **t2.large** (recommended)
   - Key pair: Create new या existing use करें
4. Network Settings → Edit:
   - Allow SSH (port 22) - Your IP only
   - Allow HTTP (port 80) - Anywhere
   - Allow HTTPS (port 443) - Anywhere
5. Storage: **30 GB** minimum
6. **Launch Instance**

### Step 2: Connect to EC2
```bash
# Windows से PuTTY use करें या
# PowerShell में:
ssh -i "your-key.pem" ubuntu@YOUR-EC2-PUBLIC-IP
```

---

## 📦 Upload Project to EC2 (5-10 minutes)

### Method 1: Using SCP (from Windows)
```powershell
scp -i "your-key.pem" ichamber_deploy.zip ubuntu@YOUR-EC2-IP:/home/ubuntu/
```

### Method 2: Using WinSCP (GUI)
1. WinSCP download करें
2. Connect with:
   - Host: YOUR-EC2-IP
   - Username: ubuntu
   - Private key: your-key.pem
3. Drag & drop `ichamber_deploy.zip`

---

## 🚀 Deployment (EC2 पर - 20-30 minutes)

### Step 1: Extract Project
```bash
cd /home/ubuntu
unzip ichamber_deploy.zip -d ichamber
cd ichamber
```

### Step 2: Update Configuration Files

#### A. Update `.env.production`:
```bash
nano .env.production
```

Change these values:
```env
SECRET_KEY=<paste your generated secret key>
ALLOWED_HOSTS=<YOUR-EC2-IP>,ichamber.org,www.ichamber.org
DATABASE_URL=postgresql://ichamber_user:STRONG_PASSWORD_HERE@localhost:5432/ichamber_db
RECAPTCHA_PUBLIC_KEY=<your key>
RECAPTCHA_PRIVATE_KEY=<your key>
```
Save: `Ctrl+X`, then `Y`, then `Enter`

#### B. Update `deploy_aws.sh`:
```bash
nano deploy_aws.sh
```

Change:
```bash
DB_PASSWORD="CHANGE_THIS_PASSWORD"  # Strong password डालें
```
Save and exit.

#### C. Update `nginx_ichamber.conf`:
```bash
nano nginx_ichamber.conf
```

Replace `YOUR_EC2_IP` with actual IP.
Save and exit.

### Step 3: Run Deployment Script
```bash
chmod +x deploy_aws.sh
./deploy_aws.sh
```

⏳ Wait 10-15 minutes... Script automatically करेगा:
- PostgreSQL install & configure
- Python environment setup  
- Django migrations
- Gunicorn setup
- Nginx configuration
- Firewall setup

---

## ✅ Verify Deployment (2 minutes)

### Check Services:
```bash
# Gunicorn check
sudo systemctl status gunicorn

# Nginx check
sudo systemctl status nginx
```

दोनों **active (running)** होने चाहिए!

### Test Website:
Browser में open करें:
```
http://YOUR-EC2-PUBLIC-IP
```

✅ Site दिख रही है? **SUCCESS!**

---

## 🌐 Domain Configuration (5 minutes)

### Step 1: Update DNS (GoDaddy/Namecheap/etc)
A Records add करें:
```
Type: A
Host: @
Value: YOUR-EC2-IP
TTL: 600

Type: A  
Host: www
Value: YOUR-EC2-IP
TTL: 600
```

### Step 2: Install SSL Certificate (FREE)
```bash
# Certbot install
sudo apt-get install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d ichamber.org -d www.ichamber.org
```

Email enter करें → Agree → Redirect choose करें

🎉 **HTTPS ready!**

---

## 🔧 Common Issues & Fixes

### Issue 1: Site not loading
```bash
# Check logs
sudo journalctl -u gunicorn -n 50
sudo tail -f /var/log/nginx/ichamber_error.log

# Restart services
sudo systemctl restart gunicorn nginx
```

### Issue 2: Static files not loading
```bash
cd /home/ubuntu/ichamber
source venv/bin/activate
python manage.py collectstatic --noinput
sudo systemctl restart nginx
```

### Issue 3: Database errors
```bash
cd /home/ubuntu/ichamber
source venv/bin/activate
python manage.py migrate
sudo systemctl restart gunicorn
```

### Issue 4: Permission errors
```bash
sudo chown -R ubuntu:www-data /home/ubuntu/ichamber
sudo chmod -R 755 /home/ubuntu/ichamber
sudo systemctl restart gunicorn nginx
```

---

## 📱 Useful Commands (Save करें!)

```bash
# Service management
sudo systemctl status gunicorn
sudo systemctl restart gunicorn
sudo systemctl stop gunicorn
sudo systemctl start gunicorn

sudo systemctl status nginx
sudo systemctl restart nginx

# Logs देखें
sudo journalctl -u gunicorn -f         # Real-time Gunicorn logs
sudo tail -f /var/log/nginx/ichamber_error.log  # Nginx errors
sudo tail -f /var/log/nginx/ichamber_access.log # Access logs

# Django management
cd /home/ubuntu/ichamber
source venv/bin/activate
python manage.py migrate              # Run migrations
python manage.py collectstatic --noinput  # Collect static files
python manage.py createsuperuser      # Create admin user

# Update code after changes
cd /home/ubuntu/ichamber
git pull origin main  # If using git
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn nginx
```

---

## ⚠️ IMPORTANT Security Notes

### After Launch, Immediately:

1. **Change Ubuntu Password**:
```bash
sudo passwd ubuntu
```

2. **Update Security Group**:
   - SSH (22): Only your IP
   - Remove 0.0.0.0/0 from SSH!

3. **Enable Auto Updates**:
```bash
sudo apt-get install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

4. **Setup Backups**:
```bash
# Database backup script
cat > /home/ubuntu/backup_db.sh << 'BACKUP'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump ichamber_db > /home/ubuntu/backups/db_$DATE.sql
# Keep only last 7 days
find /home/ubuntu/backups/ -name "db_*.sql" -mtime +7 -delete
BACKUP

chmod +x /home/ubuntu/backup_db.sh
```

---

## 📊 Monitoring Setup (Optional but recommended)

```bash
# Install htop for system monitoring
sudo apt-get install -y htop

# Check system resources
htop

# Monitor disk space
df -h

# Monitor memory
free -h
```

---

## 🎯 Launch Day Checklist (Tomorrow 10 AM)

- [ ] EC2 running
- [ ] Services active (Gunicorn + Nginx)
- [ ] Site loading on IP
- [ ] Domain pointing to EC2
- [ ] SSL certificate installed
- [ ] Test all major pages
- [ ] Test forms & reCAPTCHA
- [ ] Check admin panel
- [ ] Monitor logs for errors
- [ ] Have backup ready

---

## 🆘 Emergency Contacts & Resources

### If something breaks:
1. Check logs first (commands above)
2. Restart services
3. Check EC2 console for instance status
4. Verify security group rules

### Useful AWS Docs:
- EC2: https://docs.aws.amazon.com/ec2/
- Security Groups: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_SecurityGroups.html

---

## ✅ Success Criteria

Site is **LIVE** when:
✅ https://ichamber.org loads
✅ All pages working
✅ Forms submitting
✅ Static files (CSS/JS/Images) loading
✅ Admin panel accessible
✅ No errors in logs

---

## 📞 Quick Help Commands

```bash
# Is everything running?
sudo systemctl status gunicorn nginx postgresql

# What's using port 80?
sudo lsof -i :80

# What's using port 8000?
sudo lsof -i :8000

# Restart everything
sudo systemctl restart postgresql gunicorn nginx

# Check Django
cd /home/ubuntu/ichamber && source venv/bin/activate && python manage.py check

# Test Gunicorn directly
cd /home/ubuntu/ichamber && source venv/bin/activate && gunicorn core.wsgi:application
```

---

**All the best for tomorrow's launch! 🚀**

**Total Time Estimate: 1-1.5 hours max**

---
