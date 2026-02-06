#!/bin/bash
# deploy.sh — Deploy ClawdBot to Digital Ocean Droplet
set -euo pipefail

DROPLET_IP="${1:?Usage: ./deploy.sh <droplet-ip>}"
DEPLOY_USER="${2:-deployer}"
APP_DIR="/opt/clawdbot"

echo "Deploying ClawdBot to ${DROPLET_IP}..."

ssh "${DEPLOY_USER}@${DROPLET_IP}" << 'REMOTE_SCRIPT'
set -euo pipefail
cd /opt/clawdbot

# Pull latest code
git fetch origin main
git reset --hard origin/main

# Create secrets directory if needed
mkdir -p secrets

# Build and deploy with zero-downtime
docker compose build --parallel
docker compose up -d --remove-orphans

# Wait for health checks
echo "Waiting for services to be healthy..."
sleep 10
for service in orchestrator personal-assistant business-advisor code-generator; do
  until docker compose exec -T "$service" curl -sf http://localhost:8000/health > /dev/null 2>&1; do
    echo "  Waiting for $service..."
    sleep 5
  done
  echo "  $service is healthy"
done

# Clean up old images
docker image prune -f

echo "ClawdBot deployed successfully!"
docker compose ps
REMOTE_SCRIPT
