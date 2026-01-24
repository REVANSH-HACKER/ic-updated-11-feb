#!/bin/bash
# IChamber Deployment Verification Script
# Run this after deploy_aws.sh completes

echo "========================================="
echo "IChamber Deployment Verification"
echo "========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PASSED=0
FAILED=0

# Function to check and report
check_item() {
    local name=$1
    local command=$2

    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $name"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}✗${NC} $name"
        ((FAILED++))
        return 1
    fi
}

echo "1. Checking Services..."
echo "------------------------"
check_item "Gunicorn running" "sudo systemctl is-active --quiet gunicorn"
check_item "Nginx running" "sudo systemctl is-active --quiet nginx"
check_item "PostgreSQL running" "sudo systemctl is-active --quiet postgresql"
echo ""

echo "2. Checking Files..."
echo "------------------------"
check_item "manage.py exists" "test -f /home/ubuntu/ichamber/manage.py"
check_item ".env file exists" "test -f /home/ubuntu/ichamber/.env"
check_item "Static files collected" "test -d /home/ubuntu/ichamber/staticfiles"
check_item "Venv exists" "test -d /home/ubuntu/ichamber/venv"
echo ""

echo "3. Checking Configuration..."
echo "------------------------"
check_item "Nginx config valid" "sudo nginx -t"
check_item "Gunicorn socket accessible" "test -S /var/run/gunicorn/gunicorn.sock || netstat -tuln | grep -q 8000"
echo ""

echo "4. Checking Database..."
echo "------------------------"
cd /home/ubuntu/ichamber
source venv/bin/activate
check_item "Django can connect to DB" "python manage.py showmigrations --plan"
check_item "Migrations applied" "python manage.py showmigrations | grep -q '\[X\]'"
echo ""

echo "5. Checking Website Accessibility..."
echo "------------------------"
EC2_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "")
if [ ! -z "$EC2_IP" ]; then
    if curl -s -o /dev/null -w "%{http_code}" "http://localhost" | grep -q "200\|301\|302"; then
        echo -e "${GREEN}✓${NC} Website responding on localhost"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC} Website not responding on localhost"
        ((FAILED++))
    fi

    if curl -s -o /dev/null -w "%{http_code}" "http://$EC2_IP" | grep -q "200\|301\|302"; then
        echo -e "${GREEN}✓${NC} Website accessible from EC2 IP"
        ((PASSED++))
    else
        echo -e "${YELLOW}⚠${NC} Website not yet accessible from EC2 IP (may need time)"
        ((FAILED++))
    fi
else
    echo -e "${YELLOW}⚠${NC} Could not detect EC2 IP"
fi
echo ""

echo "6. Checking Logs for Errors..."
echo "------------------------"
GUNICORN_ERRORS=$(sudo journalctl -u gunicorn -n 50 --no-pager | grep -i "error\|critical\|failed" | wc -l)
NGINX_ERRORS=$(sudo tail -n 50 /var/log/nginx/ichamber_error.log 2>/dev/null | grep -i "error\|crit" | wc -l)

if [ "$GUNICORN_ERRORS" -eq 0 ]; then
    echo -e "${GREEN}✓${NC} No Gunicorn errors in recent logs"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠${NC} $GUNICORN_ERRORS Gunicorn errors found (check: sudo journalctl -u gunicorn -n 50)"
    ((FAILED++))
fi

if [ "$NGINX_ERRORS" -eq 0 ]; then
    echo -e "${GREEN}✓${NC} No Nginx errors in recent logs"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠${NC} $NGINX_ERRORS Nginx errors found (check: sudo tail -f /var/log/nginx/ichamber_error.log)"
    ((FAILED++))
fi
echo ""

echo "========================================="
echo "Verification Summary"
echo "========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All checks passed! Deployment successful!${NC}"
    echo ""
    if [ ! -z "$EC2_IP" ]; then
        echo "Your site is live at: http://$EC2_IP"
        echo "Admin panel: http://$EC2_IP/icham-sec-portal/"
    fi
    exit 0
else
    echo -e "${YELLOW}⚠ Some checks failed. Please review above.${NC}"
    echo ""
    echo "Common fixes:"
    echo "  - Restart services: sudo systemctl restart gunicorn nginx"
    echo "  - Check logs: sudo journalctl -u gunicorn -f"
    echo "  - Verify permissions: sudo chown -R ubuntu:www-data /home/ubuntu/ichamber"
    exit 1
fi
