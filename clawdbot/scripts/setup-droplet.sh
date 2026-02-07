#!/bin/bash
# setup-droplet.sh — One-time Digital Ocean Droplet setup
#
# Use a Docker 1-Click Droplet (Ubuntu 24.04 + Docker pre-installed)
# Recommended: $24/mo (4GB RAM, 2 vCPUs) minimum
# Production:  $48/mo (8GB RAM, 4 vCPUs) recommended
set -euo pipefail

# Security hardening
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

# Install fail2ban and certbot
apt-get update && apt-get install -y fail2ban certbot
systemctl enable fail2ban

# Create deploy user
useradd -m -s /bin/bash -G docker deployer
mkdir -p /home/deployer/.ssh
cp ~/.ssh/authorized_keys /home/deployer/.ssh/
chown -R deployer:deployer /home/deployer/.ssh

# Create app directory
mkdir -p /opt/clawdbot/secrets
chown -R deployer:deployer /opt/clawdbot

echo "Droplet ready. Next steps:"
echo "  1. Clone the repo:  su - deployer -c 'git clone <repo-url> /opt/clawdbot'"
echo "  2. Upload secrets to /opt/clawdbot/secrets/"
echo "  3. Copy .env.example to .env and fill in values"
echo "  4. Run: ./scripts/deploy.sh $(hostname -I | awk '{print $1}')"
