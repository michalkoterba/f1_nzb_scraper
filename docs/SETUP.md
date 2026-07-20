# Formula 1 NZB Scraper - Setup Guide

This guide provides detailed instructions for setting up the Formula 1 NZB Scraper on your local machine or development environment.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Getting API Keys](#getting-api-keys)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [First Run](#first-run)
6. [Verification](#verification)
7. [Troubleshooting](#troubleshooting)
8. [NZBGet Post-Processing Setup](#nzbget-post-processing-setup)
9. [Next Steps](#next-steps)

## Prerequisites

### System Requirements

- **Operating System**: Linux, macOS, or Windows
- **Python**: Version 3.9 or higher
- **Memory**: Minimum 256MB RAM
- **Disk Space**: Minimum 100MB (for logs and data storage)

### Required Services

You must have the following services already set up and accessible:

1. **Sonarr**: TV series management system
   - Version: v3 or higher recommended
   - Must have Formula 1 series added
   - API key access required

2. **NZBGet**: Download client
   - Version: 21.0 or higher recommended
   - XMLRPC access enabled
   - Valid credentials

3. **NZBFinder Account**: NZB indexer
   - Active account with API access
   - API token for RSS feeds

4. **OpenRouter API**: AI service
    - API key with available credits

### Development Tools (for manual installation)

- **Git**: For cloning the repository
- **pip**: Python package manager (usually included with Python)
- **virtualenv** or **venv**: For creating virtual environments

## Getting API Keys

### 1. OpenRouter API Key

1. Visit [OpenRouter Platform](https://openrouter.ai/)
2. Create an account or sign in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (format: `sk-or-...`)
6. Add credits to your account if needed

### 2. Sonarr API Key

1. Open Sonarr web interface
2. Go to **Settings** → **General**
3. Scroll to **Security** section
4. Copy the **API Key**

### 3. Sonarr Series ID

1. In Sonarr, navigate to **Series**
2. Click on your Formula 1 series
3. Look at the URL: `http://your-sonarr:8989/series/formula-1-5`
4. The number at the end (5) is your Series ID

Alternatively, use the API:
```bash
curl -X GET "http://your-sonarr:8989/api/v3/series" \
  -H "X-Api-Key: YOUR_SONARR_API_KEY" | jq '.[] | select(.title | contains("Formula")) | .id'
```

### 4. NZBFinder API Token

1. Log in to [NZBFinder](https://nzbfinder.ws)
2. Go to **Profile** → **API**
3. Copy your API token
4. Construct RSS URL: `https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=YOUR_TOKEN`

### 5. NZBGet Credentials

1. Open NZBGet web interface
2. Go to **Settings** → **Security**
3. Note your username and password
4. Find your host and port (usually `localhost:6789`)

## Installation

### Option 1: Manual Installation (Development)

#### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/f1-nzb-scraper.git
cd f1-nzb-scraper
```

#### Step 2: Create Virtual Environment

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Install Package

```bash
pip install -e .
```

This installs the package in editable mode, allowing you to make changes and test them immediately.

### Option 2: Docker Installation (Production)

#### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/f1-nzb-scraper.git
cd f1-nzb-scraper
```

#### Step 2: Build Docker Image

```bash
docker-compose build
```

## Configuration

### Step 1: Copy Environment Template

```bash
cp config/.env.example .env
```

### Step 2: Edit Configuration

Open `.env` in your favorite text editor and fill in the values:

```bash
# Linux/macOS
nano .env

# Windows
notepad .env
```

### Step 3: Required Configuration

Fill in these required fields:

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
NZBGET_USERNAME=your-nzbget-username
NZBGET_PASSWORD=your-nzbget-password

# RSS Feed
RSS_URL=https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=your-actual-token
```

### Step 4: Optional Configuration

Adjust these settings if needed:

```env
# How often to check for new items (in minutes)
SCRAPE_INTERVAL_MINUTES=15

# Logging detail level
LOG_LEVEL=INFO

# Retry settings
MAX_RETRIES=3
RETRY_DELAY_SECONDS=5
```

### Step 5: Validate Configuration

The application will validate your configuration on startup, but you can test it early:

```bash
python -c "from f1_nzb_scraper.config import Config; Config.validate(); print('Configuration valid!')"
```

## First Run

### Manual Installation

#### Start the Application

```bash
# Activate virtual environment if not already active
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Run the application
f1-nzb-scraper
```

Or directly with Python:

```bash
python -m f1_nzb_scraper.main
```

#### Expected Output

```
2025-01-15 10:00:00 - INFO - ================================================================================
2025-01-15 10:00:00 - INFO - Formula 1 NZB Scraper - Starting Daemon
2025-01-15 10:00:00 - INFO - ================================================================================
2025-01-15 10:00:00 - INFO - Scrape interval: 15 minutes
2025-01-15 10:00:00 - INFO - RSS URL: https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=***
2025-01-15 10:00:00 - INFO - Sonarr: http://192.168.1.100:8989
2025-01-15 10:00:00 - INFO - NZBGet: 192.168.1.100:6789
2025-01-15 10:00:00 - INFO - Series ID: 5
2025-01-15 10:00:00 - INFO - ================================================================================
2025-01-15 10:00:00 - INFO - Running initial scrape...
2025-01-15 10:00:01 - INFO - Starting new scrape cycle
```

### Docker Installation

#### Start the Container

```bash
docker-compose up -d
```

#### View Logs

```bash
docker-compose logs -f
```

#### Stop the Container

```bash
docker-compose down
```

## Verification

### Check Application Status

1. **Logs**: Verify no errors in the logs
   ```bash
   # Manual installation
   tail -f logs/f1_nzb_scraper.log

   # Docker
   docker-compose logs -f f1-nzb-scraper
   ```

2. **Data Storage**: Check that processed items are being saved
   ```bash
   ls -lh data/
   cat data/nzb_items.json
   ```

3. **NZBGet Queue**: Check NZBGet for new downloads
   - Open NZBGet web interface
   - Look for Formula1 category items

4. **Sonarr Activity**: Check Sonarr for download activity
   - Open Sonarr web interface
   - Go to Activity
   - Look for Formula 1 downloads

### Test Individual Components

#### Test RSS Parsing

```bash
python -c "
from f1_nzb_scraper.scrapers.rss_parser import parse_rss_feed
from f1_nzb_scraper.config import Config
items = parse_rss_feed(Config.RSS_URL)
print(f'Found {len(items)} items')
"
```

#### Test Sonarr Connection

```bash
python -c "
from f1_nzb_scraper.services.sonarr import SonarrService
sonarr = SonarrService()
episodes = sonarr.get_monitored_episodes_without_files()
print(f'Found {len(episodes)} missing episodes')
"
```

#### Test NZBGet Connection

```bash
python -c "
from xmlrpc.client import ServerProxy
from f1_nzb_scraper.config import Config
server = ServerProxy(Config.get_nzbget_url())
version = server.version()
print(f'NZBGet version: {version}')
"
```

## Troubleshooting

### Configuration Errors

**Error**: `Missing required environment variables`

**Solution**: Ensure all required variables are set in `.env` file
```bash
grep -E "^(OPENROUTER_API_KEY|SONARR_URL|SONARR_API_KEY|RSS_URL)=" .env
```

### Connection Errors

**Error**: `Error fetching RSS feed`

**Solution**:
1. Check RSS URL is correct
2. Verify API token is valid
3. Test connectivity: `curl "YOUR_RSS_URL"`

**Error**: `Error fetching episodes from Sonarr`

**Solution**:
1. Verify Sonarr URL is accessible
2. Check API key is correct
3. Test: `curl -H "X-Api-Key: YOUR_KEY" http://your-sonarr:8989/api/v3/series`

**Error**: `Error uploading to NZBGet`

**Solution**:
1. Verify NZBGet is running
2. Check credentials
3. Test XMLRPC access

### Permission Errors

**Error**: `Permission denied` writing to logs or data directories

**Solution**:
```bash
mkdir -p data logs
chmod 755 data logs
```

### Python Version Issues

**Error**: `SyntaxError` or features not available

**Solution**: Verify Python version
```bash
python --version  # Should be 3.9 or higher
```

### Import Errors

**Error**: `ModuleNotFoundError`

**Solution**: Reinstall dependencies
```bash
pip install --upgrade -r requirements.txt
```

## NZBGet Post-Processing Setup

After the main application is running, you need to configure NZBGet to automatically process downloaded files.

### Quick Setup

1. **Copy the post-processing script to NZBGet**:
   ```bash
   # Linux/macOS
   cp postprocess/formula1_post_processor.py /path/to/nzbget/scripts/
   chmod +x /path/to/nzbget/scripts/formula1_post_processor.py

   # Windows
   copy postprocess\formula1_post_processor.py "C:\Program Files\NZBGet\scripts\"
   ```

2. **Configure in NZBGet Web Interface**:
   - Go to **Settings > EXTENSION SCRIPTS**
   - Add `formula1_post_processor.py` to the script list
   - Configure script options:
     - **SonarrUrl**: Your Sonarr URL (e.g., `http://192.168.1.100:8989`)
     - **SonarrApiKey**: Your Sonarr API key
     - **VideoExtensions**: `.mkv,.mp4,.avi,.mov,.wmv,.flv,.webm`

3. **Create Formula1 category**:
   - Go to **Settings > CATEGORIES**
   - Create category named `Formula1`
   - Set **Post-processing Script**: `formula1_post_processor.py`
   - Enable **Unpack** and **Delete** after successful processing

4. **Test the setup**:
   - In NZBGet Settings > Extension Scripts
   - Find `formula1_post_processor.py`
   - Click **Test** button
   - Should show: `[SUCCESS] Connected to Sonarr v4.x.x`

For detailed instructions, see [NZBGET_POSTPROCESSING.md](NZBGET_POSTPROCESSING.md).

## Next Steps

After successful setup:

1. **Configure NZBGet post-processing** (see above)
2. Monitor the first few scrape cycles in the logs
3. Verify items are being matched correctly
4. Check NZBGet queue for proper categorization
5. Verify post-processing moves files to Sonarr library
6. Adjust `SCRAPE_INTERVAL_MINUTES` if needed
7. Set up as a system service (see [DEPLOYMENT.md](DEPLOYMENT.md))

## Support

If you encounter issues not covered here:

1. Check the [README.md](README.md) for general information
2. Review logs for detailed error messages
3. Consult [API.md](API.md) for module documentation
4. Open an issue on GitHub with:
   - Error messages
   - Relevant log excerpts
   - Configuration (with secrets redacted)
   - Environment details (OS, Python version, etc.)