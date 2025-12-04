#!/bin/bash
# Deployment script for IoT Dashboard (Host Nginx Setup)
#
# Usage: ./scripts/deploy.sh
#
# This script:
#   1. Builds the frontend and copies static files to /var/www/iot-dashboard
#   2. Runs backend and mosquitto in Docker
#   3. Configures host Nginx properly

set -e

echo "🚀 IoT Dashboard Deployment Script"
echo "==================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
WEB_ROOT="/var/www/iot-dashboard"
NGINX_SITE="iot-dashboard"
NGINX_AVAILABLE="/etc/nginx/sites-available/$NGINX_SITE"
NGINX_ENABLED="/etc/nginx/sites-enabled/$NGINX_SITE"
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo -e "${YELLOW}Project directory:${NC} $PROJECT_DIR"
echo ""

# Step 1: Build frontend and copy to web directory
echo -e "${GREEN}[1/3]${NC} Building frontend and copying files..."
cd "$PROJECT_DIR/frontend"
npm ci
npm run build
echo "✓ Frontend built successfully"

# Create web directory if not exists
sudo mkdir -p "$WEB_ROOT"
echo "✓ Web directory ready"

# Copy static files
sudo rm -rf "$WEB_ROOT"/*
sudo cp -r "$PROJECT_DIR/frontend/dist"/* "$WEB_ROOT/"
sudo chown -R www-data:www-data "$WEB_ROOT"
echo "✓ Static files copied to $WEB_ROOT"
echo ""

# Step 2: Run backend in Docker
echo -e "${GREEN}[2/3]${NC} Starting backend and mosquitto in Docker..."
cd "$PROJECT_DIR"
docker compose up -d --build backend mosquitto
echo "✓ Docker containers started"
echo ""

# Wait a moment for containers to be ready
sleep 2

# Verify containers are running
if ! docker ps | grep -q iot_backend; then
    echo -e "${RED}⚠ Warning: Backend container may not be running${NC}"
fi
if ! docker ps | grep -q iot_mosquitto; then
    echo -e "${RED}⚠ Warning: Mosquitto container may not be running${NC}"
fi
echo ""

# Step 3: Configure host Nginx
echo -e "${GREEN}[3/3]${NC} Configuring host Nginx..."

# Check if nginx is installed
if ! command -v nginx &> /dev/null; then
    echo -e "${RED}Error: Nginx is not installed. Please install it first:${NC}"
    echo "  sudo apt-get update && sudo apt-get install -y nginx"
    exit 1
fi

# Copy nginx configuration
if [ -f "$PROJECT_DIR/nginx/nginx.host.conf" ]; then
    sudo cp "$PROJECT_DIR/nginx/nginx.host.conf" "$NGINX_AVAILABLE"
    echo "✓ Nginx config copied to $NGINX_AVAILABLE"
else
    echo -e "${RED}Error: nginx/nginx.host.conf not found${NC}"
    exit 1
fi

# Enable site
if [ ! -L "$NGINX_ENABLED" ]; then
    sudo ln -s "$NGINX_AVAILABLE" "$NGINX_ENABLED"
    echo "✓ Nginx site enabled"
else
    echo "✓ Nginx site already enabled"
fi

# Test nginx configuration
if sudo nginx -t 2>/dev/null; then
    echo "✓ Nginx configuration test passed"
    sudo systemctl reload nginx
    echo "✓ Nginx reloaded"
else
    echo -e "${RED}Error: Nginx configuration test failed${NC}"
    echo "Please check the configuration manually: sudo nginx -t"
    exit 1
fi
echo ""

# Summary
echo "==================================="
echo -e "${GREEN}✓ Deployment complete!${NC}"
echo ""
echo "Running containers:"
docker compose ps backend mosquitto
echo ""
echo "Nginx configuration:"
echo "  Available: $NGINX_AVAILABLE"
echo "  Enabled: $NGINX_ENABLED"
echo ""
echo "Next steps:"
echo "  1. Update server_name in $NGINX_AVAILABLE if needed"
echo "  2. Test the site: http://your-domain-or-ip"
echo "  3. Configure SSL/HTTPS if needed"

