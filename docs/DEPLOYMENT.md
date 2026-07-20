# Formula 1 NZB Scraper - Deployment Guide

This guide provides step-by-step instructions for deploying the Formula 1 NZB Scraper on an Ubuntu server using Docker.

## Table of Contents

1. [Server Requirements](#server-requirements)
2. [Initial Server Setup](#initial-server-setup)
3. [Docker Installation](#docker-installation)
4. [Application Deployment](#application-deployment)
5. [Configuration](#configuration)
6. [Running the Application](#running-the-application)
7. [Maintenance](#maintenance)
8. [Monitoring](#monitoring)
9. [Troubleshooting](#troubleshooting)
10. [Security Considerations](#security-considerations)

## Server Requirements

### Minimum Requirements

- **OS**: Ubuntu 20.04 LTS or higher
- **CPU**: 1 core
- **RAM**: 512MB
- **Storage**: 5GB available disk space
- **Network**: Internet connectivity

### Recommended Requirements

- **OS**: Ubuntu 22.04 LTS
- **CPU**: 2 cores
- **RAM**: 1GB
- **Storage**: 10GB available disk space
- **Network**: Stable internet connection with low latency

### Prerequisites

- Root or sudo access
- SSH access to the server
- Basic familiarity with Linux command line

## Initial Server Setup

### Step 1: Update System

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 2: Create Application User (Optional but Recommended)

```bash
# Create user
sudo useradd -m -s /bin/bash f1scraper

# Add to docker group (we'll create this group later)
sudo usermod -aG docker f1scraper

# Set password
sudo passwd f1scraper
```

### Step 3: Configure Firewall (if using UFW)

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Enable firewall
sudo ufw enable
```

Note: The application doesn't need any incoming ports open as it only makes outbound connections.

## Docker Installation

### Step 1: Install Docker

```bash
# Remove old versions
sudo apt remove docker docker-engine docker.io containerd runc

# Install prerequisites
sudo apt install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
```

### Step 2: Verify Docker Installation

```bash
sudo docker run hello-world
```

### Step 3: Install Docker Compose

Docker Compose is included with Docker Engine, but you can verify:

```bash
docker compose version
```

If you need standalone Docker Compose:

```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Step 4: Configure Docker to Start on Boot

```bash
sudo systemctl enable docker
sudo systemctl start docker
```

## Application Deployment

### Step 1: Choose Installation Directory

```bash
# Option 1: Install in user's home directory
cd /home/f1scraper
mkdir -p apps
cd apps

# Option 2: Install in /opt (requires sudo)
sudo mkdir -p /opt/f1-nzb-scraper
cd /opt/f1-nzb-scraper
```

### Step 2: Clone Repository

```bash
# If using git (recommended)
git clone https://github.com/yourusername/f1-nzb-scraper.git
cd f1-nzb-scraper

# Or download and extract
wget https://github.com/yourusername/f1-nzb-scraper/archive/main.zip
unzip main.zip
cd f1-nzb-scraper-main
```

### Step 3: Set Permissions

```bash
# If using dedicated user
sudo chown -R f1scraper:f1scraper /opt/f1-nzb-scraper

# Create data and log directories
mkdir -p data logs
chmod 755 data logs
```

## Configuration

### Step 1: Create Environment File

```bash
cp config/.env.example .env
```

### Step 2: Edit Configuration

```bash
nano .env
```

Fill in your configuration:

```env
# OpenRouter API
OPENROUTER_API_KEY=sk-or-your-api-key-here

# Sonarr
SONARR_URL=http://192.168.1.100:8989
SONARR_API_KEY=your-sonarr-api-key
SONARR_SERIES_ID=5

# NZBGet
NZBGET_HOST=192.168.1.100
NZBGET_PORT=6789
NZBGET_USERNAME=nzbget
NZBGET_PASSWORD=password

# RSS Feed
RSS_URL=https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=your-token

# Optional settings
SCRAPE_INTERVAL_MINUTES=15
LOG_LEVEL=INFO
```

### Step 3: Secure Environment File

```bash
chmod 600 .env
```

This ensures only the owner can read/write the file containing sensitive information.

## Running the Application

### Build and Start

```bash
docker compose build
docker compose up -d
```

### Verify Running

```bash
docker compose ps
```

Expected output:
```
NAME                COMMAND                  SERVICE             STATUS
f1-nzb-scraper      "python -m f1_nzb_s…"   f1-nzb-scraper      running
```

### View Logs

```bash
# Follow logs in real-time
docker compose logs -f

# View last 100 lines
docker compose logs --tail=100

# View logs for specific time range
docker compose logs --since 2h
```

### Stop Application

```bash
docker compose down
```

### Restart Application

```bash
docker compose restart
```

## Maintenance

### Updating the Application

```bash
# Stop the application
docker compose down

# Pull latest changes
git pull origin main

# Rebuild and restart
docker compose build
docker compose up -d
```

### Viewing Logs

```bash
# Application logs (from logging module)
tail -f logs/f1_nzb_scraper.log

# Docker container logs
docker compose logs -f
```

### Backing Up Data

```bash
# Create backup directory
mkdir -p ~/backups

# Backup processed items
cp data/nzb_items.json ~/backups/nzb_items_$(date +%Y%m%d).json

# Backup environment file
cp .env ~/backups/env_$(date +%Y%m%d).backup
```

### Log Rotation

Logs are automatically rotated by the application (10MB max, 5 backups).

To manage Docker logs:

```bash
# Edit /etc/docker/daemon.json
sudo nano /etc/docker/daemon.json
```

Add:
```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

Restart Docker:
```bash
sudo systemctl restart docker
docker compose up -d
```

## Monitoring

### Check Container Status

```bash
docker compose ps
docker stats f1-nzb-scraper
```

### Monitor Resource Usage

```bash
# CPU and memory usage
docker stats

# Disk usage
docker system df

# Check logs size
du -sh logs/
```

### Health Checks

```bash
# Check container health
docker inspect --format='{{.State.Health.Status}}' f1-nzb-scraper
```

### Create Monitoring Script

Create `/usr/local/bin/f1-scraper-check.sh`:

```bash
#!/bin/bash
CONTAINER_NAME="f1-nzb-scraper"

if [ "$(docker inspect -f '{{.State.Running}}' $CONTAINER_NAME 2>/dev/null)" != "true" ]; then
    echo "Container $CONTAINER_NAME is not running!"
    # Optional: Send notification or restart
    # cd /opt/f1-nzb-scraper && docker compose up -d
fi
```

Make executable and add to cron:
```bash
sudo chmod +x /usr/local/bin/f1-scraper-check.sh
sudo crontab -e
```

Add line:
```
*/5 * * * * /usr/local/bin/f1-scraper-check.sh
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs

# Check configuration
docker compose config

# Validate .env file
cat .env | grep -v '^#' | grep -v '^$'
```

### Permission Denied Errors

```bash
# Fix ownership
sudo chown -R f1scraper:f1scraper /opt/f1-nzb-scraper

# Fix permissions
chmod 755 data logs
chmod 600 .env
```

### Network Connectivity Issues

```bash
# Test from container
docker compose exec f1-nzb-scraper ping -c 3 openrouter.ai

# Check DNS
docker compose exec f1-nzb-scraper nslookup openrouter.ai
```

### High Memory Usage

```bash
# Check current usage
docker stats f1-nzb-scraper

# Set memory limit in docker-compose.yaml
# Already configured to 512MB max
```

### Application Crashes

```bash
# View crash logs
docker compose logs --tail=100

# Check system logs
sudo journalctl -u docker -n 100

# Restart with verbose logging
# Edit .env: LOG_LEVEL=DEBUG
docker compose restart
```

## Security Considerations

### 1. Environment File Security

```bash
# Ensure .env is not world-readable
chmod 600 .env

# Never commit .env to version control
# Already in .gitignore
```

### 2. Network Security

```bash
# If Sonarr/NZBGet are on same server, use localhost
SONARR_URL=http://localhost:8989
NZBGET_HOST=localhost

# If using Docker network
# See docker-compose.yaml network configuration
```

### 3. User Permissions

```bash
# Run as non-root user
# Already configured in docker-compose.yaml
```

### 4. Regular Updates

```bash
# Update base image
docker compose pull
docker compose up -d

# Update system
sudo apt update && sudo apt upgrade -y
```

### 5. Firewall Configuration

```bash
# Only allow necessary outbound connections
# The application only needs outbound HTTPS
```

### 6. Secrets Management

For production environments, consider using Docker secrets:

```yaml
# docker-compose.yaml
secrets:
  openrouter_key:
    file: ./secrets/openrouter_key.txt
```

## Auto-Start on System Boot

Docker Compose will automatically restart containers if configured with `restart: unless-stopped` (already set in docker-compose.yaml).

Verify:
```bash
sudo systemctl status docker
```

Should show: `enabled`

## Performance Tuning

### Adjust Scrape Interval

For busy feeds or to reduce API usage:
```env
SCRAPE_INTERVAL_MINUTES=30  # Reduce frequency
```

### Adjust Retry Settings

For unstable connections:
```env
MAX_RETRIES=5
RETRY_DELAY_SECONDS=10
```

### Log Level

Reduce log verbosity in production:
```env
LOG_LEVEL=WARNING  # Only warnings and errors
```

## Cleanup

### Remove Old Logs

```bash
find logs/ -name "*.log.*" -mtime +30 -delete
```

### Clean Docker Resources

```bash
# Remove unused containers/images
docker system prune -a

# View disk usage
docker system df
```

## Next Steps

After successful deployment:

1. Monitor the first 24 hours of operation
2. Verify downloads are working correctly
3. Set up backup schedule
4. Document any custom configurations
5. Plan for updates and maintenance windows

## Support

For deployment issues:

1. Check logs: `docker compose logs`
2. Verify configuration: `docker compose config`
3. Review [SETUP.md](SETUP.md) for configuration help
4. Open GitHub issue with deployment details