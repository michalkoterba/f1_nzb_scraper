# Docker Setup Guide

Quick guide for deploying Formula 1 NZB Scraper with Docker.

## Prerequisites

- Docker and Docker Compose installed
- Access to Sonarr and NZBGet instances
- API keys configured

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/f1-nzb-scraper.git
cd f1-nzb-scraper
```

### 2. Create .env File

**IMPORTANT**: The `.env` file must be in the **same directory** as `docker-compose.yaml` (the project root).

```bash
# Copy the example file
cp config/.env.example .env

# Edit with your configuration
nano .env  # or use any text editor
```

Your directory structure should look like:
```
f1-nzb-scraper/
├── docker-compose.yaml
├── Dockerfile
├── .env                    <-- Your filled .env file here!
├── src/
├── config/
│   └── .env.example
└── ...
```

### 3. Fill in Your Configuration

Edit `.env` with your actual values:

```env
# OpenRouter API
OPENROUTER_API_KEY=sk-or-your-actual-api-key-here

# Sonarr
SONARR_URL=http://192.168.1.100:8989
SONARR_API_KEY=your-actual-sonarr-api-key
SONARR_SERIES_ID=5

# NZBGet
NZBGET_HOST=192.168.1.100
NZBGET_PORT=6789
NZBGET_USERNAME=your-username
NZBGET_PASSWORD=your-password
NZBGET_CATEGORY=Formula1

# RSS Feed
RSS_URL=https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=your-token

# Optional settings
SCRAPE_INTERVAL_MINUTES=15
LOG_LEVEL=INFO
```

### 4. Build and Run

```bash
# Build the Docker image
docker-compose build

# Start the container in detached mode
docker-compose up -d
```

### 5. Verify It's Running

```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs -f

# Check last 50 lines
docker-compose logs --tail=50
```

## How .env Works with Docker

**Important Points:**

1. **Location**: `.env` file stays on your host machine in the project root
2. **Not Copied**: The `.env` file is **NOT copied** into the Docker container
3. **Environment Variables**: Docker Compose reads `.env` and passes values as environment variables
4. **Security**: The `.env` file is listed in `.dockerignore` to prevent accidental copying

**docker-compose.yaml configuration:**
```yaml
env_file:
  - .env  # Reads .env from same directory as docker-compose.yaml
```

This tells Docker Compose to:
- Read all variables from `.env`
- Pass them as environment variables to the container
- Make them accessible via `os.environ.get()` in Python

## Container Management

### Start the container
```bash
docker-compose up -d
```

### Stop the container
```bash
docker-compose down
```

### Restart the container
```bash
docker-compose restart
```

### View logs
```bash
# Follow logs in real-time
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100
```

### Execute commands in container
```bash
# Open shell in container
docker-compose exec f1-nzb-scraper /bin/bash

# Run Python command
docker-compose exec f1-nzb-scraper python -c "from f1_nzb_scraper.config import Config; print(Config.SONARR_URL)"
```

### Rebuild after code changes
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Data Persistence

The following directories are mounted as volumes (data persists when container stops):

- `./data` → `/app/data` - Processed items database
- `./logs` → `/app/logs` - Application logs

These directories are created automatically on first run.

## Troubleshooting

### Container exits immediately

**Check logs:**
```bash
docker-compose logs
```

**Common causes:**
- Missing required environment variables in `.env`
- Invalid API keys
- Network connectivity issues to Sonarr/NZBGet

### Cannot connect to Sonarr/NZBGet

**If services are on host machine:**
- Use host IP address (e.g., `192.168.1.100`), NOT `localhost`
- `localhost` inside container refers to the container itself, not your host

**If services are in Docker:**
- Use Docker service names (e.g., `http://sonarr:8989`)
- Make sure all containers are on the same Docker network

### .env file not found

**Error:** `WARN[0000] /path/to/docker-compose.yaml: couldn't find env file`

**Solution:**
```bash
# Make sure .env is in the same directory as docker-compose.yaml
ls -la .env

# If missing, create it
cp config/.env.example .env
# Then edit .env with your values
```

### Permission errors with volumes

**On Linux:**
```bash
# Create directories with correct permissions
mkdir -p data logs
chmod 755 data logs
```

## Network Configuration

### Sonarr/NZBGet on Same Docker Network

If your Sonarr and NZBGet are also running in Docker on the same network:

1. **Uncomment network configuration** in `docker-compose.yaml`:
```yaml
networks:
  - media

networks:
  media:
    external: true
```

2. **Update .env** to use Docker service names:
```env
SONARR_URL=http://sonarr:8989
NZBGET_HOST=sonarr
```

## Updating the Application

### Pull latest code
```bash
cd f1-nzb-scraper
git pull origin main
```

### Rebuild and restart
```bash
docker-compose down
docker-compose build
docker-compose up -d
```

### Keep your .env file
Your `.env` file is not tracked by Git (it's in `.gitignore`), so it won't be overwritten when you pull updates.

## Health Checks

The container includes health checks that run every 5 minutes:

```bash
# Check health status
docker-compose ps

# Should show "healthy" status
```

If unhealthy, check logs:
```bash
docker-compose logs --tail=100
```

## Resource Limits

The container has resource limits configured:

- **CPU**: Max 1.0 core, min 0.25 core
- **Memory**: Max 512MB, min 128MB

Adjust in `docker-compose.yaml` if needed:
```yaml
deploy:
  resources:
    limits:
      cpus: '2.0'      # Increase if needed
      memory: 1G       # Increase if needed
```

## Production Deployment

For production on Ubuntu server, see detailed guide: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

Key recommendations:
- Use systemd for automatic startup
- Configure log rotation
- Set up monitoring
- Use reverse proxy if exposing services
- Regular backups of `data/` directory

## Support

For more detailed information:
- [Setup Guide](docs/SETUP.md) - Comprehensive setup instructions
- [README](docs/README.md) - Full documentation
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment on Ubuntu