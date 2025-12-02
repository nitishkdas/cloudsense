#!/bin/bash
# Deployment script for IoT Dashboard (Minimal Setup)
#
# Usage: ./scripts/deploy.sh
#
# This script:
#   1. Builds the frontend
#   2. Copies static files to /var/www/iot-dashboard
#   3. Restarts Docker containers

set -e

echo "🚀 IoT Dashboard Deployment Script"
echo "==================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
WEB_ROOT="/var/www/iot-dashboard"
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo -e "${YELLOW}Project directory:${NC} $PROJECT_DIR"
echo ""

# Step 1: Build frontend
echo -e "${GREEN}[1/4]${NC} Building frontend..."
cd "$PROJECT_DIR/frontend"
npm ci
npm run build
echo "✓ Frontend built successfully"
echo ""

# Step 2: Create web directory if not exists
echo -e "${GREEN}[2/4]${NC} Preparing web directory..."
sudo mkdir -p "$WEB_ROOT"
echo "✓ Web directory ready"
echo ""

# Step 3: Copy static files
echo -e "${GREEN}[3/4]${NC} Copying static files..."
sudo rm -rf "$WEB_ROOT"/*
sudo cp -r "$PROJECT_DIR/frontend/dist"/* "$WEB_ROOT/"
sudo chown -R www-data:www-data "$WEB_ROOT"
echo "✓ Static files copied to $WEB_ROOT"
echo ""

# Step 4: Restart Docker containers
echo -e "${GREEN}[4/4]${NC} Restarting Docker containers..."
cd "$PROJECT_DIR"
docker compose -f docker-compose.minimal.yml up -d --build
echo "✓ Docker containers restarted"
echo ""

# Summary
echo "==================================="
echo -e "${GREEN}✓ Deployment complete!${NC}"
echo ""
echo "Running containers:"
docker compose -f docker-compose.minimal.yml ps
echo ""
echo "Next steps:"
echo "  1. Ensure Nginx is configured: /etc/nginx/sites-available/iot-dashboard"
echo "  2. Test the site: https://yourdomain.com"

