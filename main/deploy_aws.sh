#!/bin/bash
# IChamber AWS Deployment Script
# Run this script on your AWS EC2 Ubuntu instance

set -e  # Exit on any error

echo "========================================="
echo "IChamber AWS Deployment Script"
echo "========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Variables - PRE-CONFIGURED (Don't change unless you modify .env.production)
PROJECT_NAME="ichamber"
PROJECT_DIR="/home/ubuntu/$PROJECT_NAME"
DOMAIN="ichamber.org"
DB_NAME="ichamber_db"
DB_USER="ichamber2025"
DB_PASSWORD="Icham-admin-Nitya"

echo -e "${GREEN}Step 1: System Update${NC}"
sudo apt-get update
sudo apt-get upgrade -y

echo -e "${GREEN}Step 2: Installing Dependencies${NC}"
sudo apt-get install -y python3-pip python3-dev python3-venv
sudo apt-get install -y nginx postgresql postgresql-contrib
sudo apt-get install -y libpq-dev build-essential
sudo apt-get install -y git curl

echo -e "${GREEN}Step 3: Setting up PostgreSQL Database${NC}"
# Check if database already exists
DB_EXISTS=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='$DB_NAME'")
if [ "$DB_EXISTS" = "1" ]; then
    echo -e "${YELLOW}Database $DB_NAME already exists, skipping creation${NC}"
else
    sudo -u postgres psql <<EOSQL
CREATE DATABASE $DB_NAME;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
ALTER ROLE $DB_USER SET client_encoding TO 'utf8';
ALTER ROLE $DB_USER SET default_transaction_isolation TO 'read committed';
ALTER ROLE $DB_USER SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
EOSQL
    echo -e "${GREEN}Database created successfully${NC}"
fi

echo -e "${GREEN}Step 4: Verifying Project Directory${NC}"
# Get current directory
CURRENT_DIR=$(pwd)
echo -e "${YELLOW}Current directory: $CURRENT_DIR${NC}"

# Check if we're in the right place
if [ ! -f "manage.py" ]; then
    echo -e "${RED}ERROR: manage.py not found!${NC}"
    echo -e "${RED}Please run this script from /home/ubuntu/ichamber directory${NC}"
    echo -e "${YELLOW}Run: cd /home/ubuntu/ichamber && ./deploy_aws.sh${NC}"
    exit 1
fi

# Set permissions
sudo chown -R ubuntu:www-data $CURRENT_DIR
PROJECT_DIR=$CURRENT_DIR

echo -e "${GREEN}Step 5: Setting up Python Virtual Environment${NC}"
python3 -m venv venv
source venv/bin/activate

echo -e "${GREEN}Step 6: Installing Python Packages${NC}"
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

echo -e "${GREEN}Step 7: Setting up .env file${NC}"
cp .env.production .env

# Get EC2 public IP
echo -e "${YELLOW}Detecting EC2 public IP...${NC}"
EC2_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "")
if [ -z "$EC2_IP" ]; then
    echo -e "${YELLOW}Warning: Could not auto-detect EC2 IP${NC}"
    echo -e "${YELLOW}You may need to manually update ALLOWED_HOSTS in .env${NC}"
else
    echo -e "${GREEN}EC2 Public IP: $EC2_IP${NC}"
    # Update ALLOWED_HOSTS with actual EC2 IP
    sed -i "s/YOUR_EC2_IP_HERE/$EC2_IP/g" .env
    echo -e "${GREEN}Updated ALLOWED_HOSTS with EC2 IP${NC}"
fi

echo -e "${GREEN}Step 8: Django Setup${NC}"
# Collect static files
echo -e "${YELLOW}Collecting static files...${NC}"
if python manage.py collectstatic --noinput; then
    echo -e "${GREEN}Static files collected successfully${NC}"
else
    echo -e "${RED}ERROR: Failed to collect static files${NC}"
    exit 1
fi

# Run migrations
echo -e "${YELLOW}Running database migrations...${NC}"
if python manage.py migrate; then
    echo -e "${GREEN}Database migrations completed${NC}"
else
    echo -e "${RED}ERROR: Database migrations failed${NC}"
    exit 1
fi

# Verify Django installation
echo -e "${YELLOW}Verifying Django setup...${NC}"
if python manage.py check --deploy; then
    echo -e "${GREEN}Django checks passed${NC}"
else
    echo -e "${YELLOW}Warning: Some Django deployment checks failed (non-critical)${NC}"
fi

echo -e "${GREEN}Step 8.1: Creating Admin Superuser${NC}"
if python setup/create_superuser.py; then
    echo -e "${GREEN}Admin user created successfully${NC}"
    echo -e "${YELLOW}Admin URL: https://ichamber.org/icham-sec-portal/${NC}"
    echo -e "${YELLOW}Username: admin | Password: Icham-admin-Nitya${NC}"
else
    echo -e "${YELLOW}Warning: Admin user creation failed (may already exist)${NC}"
fi

echo -e "${GREEN}Step 9: Creating Log Directories${NC}"
sudo mkdir -p /var/log/gunicorn
sudo mkdir -p /var/run/gunicorn
sudo chown -R ubuntu:www-data /var/log/gunicorn
sudo chown -R ubuntu:www-data /var/run/gunicorn

echo -e "${GREEN}Step 10: Setting up Gunicorn Service${NC}"
sudo cp gunicorn.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gunicorn

# Start Gunicorn and verify
echo -e "${YELLOW}Starting Gunicorn service...${NC}"
sudo systemctl start gunicorn
sleep 3  # Give it time to start

if sudo systemctl is-active --quiet gunicorn; then
    echo -e "${GREEN}Gunicorn is running successfully${NC}"
else
    echo -e "${RED}ERROR: Gunicorn failed to start!${NC}"
    echo -e "${YELLOW}Checking logs...${NC}"
    sudo journalctl -u gunicorn -n 20 --no-pager
    exit 1
fi

echo -e "${GREEN}Step 11: Setting up Nginx${NC}"
# Update nginx config with EC2 IP if detected
if [ ! -z "$EC2_IP" ]; then
    sed -i "s/YOUR_EC2_IP/$EC2_IP/g" nginx_ichamber.conf
    echo -e "${GREEN}Updated nginx config with EC2 IP${NC}"
fi

sudo cp nginx_ichamber.conf /etc/nginx/sites-available/ichamber
sudo ln -sf /etc/nginx/sites-available/ichamber /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
echo -e "${YELLOW}Testing nginx configuration...${NC}"
if sudo nginx -t; then
    echo -e "${GREEN}Nginx configuration is valid${NC}"
    sudo systemctl restart nginx
else
    echo -e "${RED}ERROR: Nginx configuration test failed!${NC}"
    echo -e "${YELLOW}Please check /var/log/nginx/error.log${NC}"
    exit 1
fi

echo -e "${GREEN}Step 12: Setting up Firewall${NC}"
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}🎉 DEPLOYMENT COMPLETE! 🎉${NC}"
echo -e "${GREEN}=========================================${NC}"
echo -e ""

# Show access URLs
if [ ! -z "$EC2_IP" ]; then
    echo -e "${GREEN}✅ Your site is now accessible at:${NC}"
    echo -e "${YELLOW}   http://$EC2_IP${NC}"
    echo -e ""
    echo -e "${GREEN}✅ Admin Panel:${NC}"
    echo -e "${YELLOW}   http://$EC2_IP/icham-sec-portal/${NC}"
    echo -e "${YELLOW}   Username: admin${NC}"
    echo -e "${YELLOW}   Password: Icham-admin-Nitya${NC}"
else
    echo -e "${YELLOW}Your site should now be accessible at: http://YOUR_EC2_IP${NC}"
fi

echo -e ""
echo -e "${GREEN}📋 Next Steps:${NC}"
echo -e "1. Test website: Open http://$EC2_IP in browser"
echo -e "2. Configure GoDaddy DNS to point to: $EC2_IP"
echo -e "3. Install SSL: sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN"
echo -e ""

echo -e "${GREEN}📊 Service Status:${NC}"
if sudo systemctl is-active --quiet gunicorn; then
    echo -e "  Gunicorn: ${GREEN}✓ Running${NC}"
else
    echo -e "  Gunicorn: ${RED}✗ Not Running${NC}"
fi

if sudo systemctl is-active --quiet nginx; then
    echo -e "  Nginx:    ${GREEN}✓ Running${NC}"
else
    echo -e "  Nginx:    ${RED}✗ Not Running${NC}"
fi

if sudo systemctl is-active --quiet postgresql; then
    echo -e "  PostgreSQL: ${GREEN}✓ Running${NC}"
else
    echo -e "  PostgreSQL: ${RED}✗ Not Running${NC}"
fi

echo -e ""
echo -e "${YELLOW}💡 Useful Commands:${NC}"
echo -e "  Restart services:  sudo systemctl restart gunicorn nginx"
echo -e "  Check status:      sudo systemctl status gunicorn nginx"
echo -e "  View logs:         sudo journalctl -u gunicorn -f"
echo -e "  Nginx logs:        sudo tail -f /var/log/nginx/ichamber_error.log"
echo -e ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}Ready for production! 🚀${NC}"
echo -e "${GREEN}=========================================${NC}"
