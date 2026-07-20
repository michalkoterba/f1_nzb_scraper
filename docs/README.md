# Formula 1 NZB Scraper

An intelligent, automated NZB scraper for Formula 1 content that integrates with Sonarr and NZBGet, using AI-powered episode matching to ensure accurate downloads.

## Features

- **Automated Scraping**: Continuously monitors RSS feeds for new Formula 1 releases
- **AI-Powered Matching**: Uses OpenRouter LLM to intelligently match releases to episodes
- **Sonarr Integration**: Queries monitored episodes without files
- **NZBGet Integration**: Automatically uploads matched NZBs with proper metadata
- **Post-Processing**: Automated file renaming, moving to Sonarr library, and rescan triggering
- **Duplicate Prevention**: Tracks processed items to avoid redundant downloads
- **Robust Error Handling**: Retry logic with exponential backoff
- **Comprehensive Logging**: Detailed logs to file and console
- **Docker Support**: Ready for containerized deployment
- **Continuous Operation**: Runs as a daemon with configurable scheduling

## Quick Start

### Prerequisites

- Python 3.9 or higher
- Sonarr instance with API access
- NZBGet instance with XMLRPC access
- NZBFinder account with API token
- OpenRouter API key

### Installation

#### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/michalkoterba/f1-nzb-scraper.git
cd f1-nzb-scraper

# IMPORTANT: Create .env in project root (same directory as docker-compose.yaml)
cp config/.env.example .env
# Edit .env with your configuration

# Build and run with Docker Compose
docker-compose build
docker-compose up -d

# View logs
docker-compose logs -f
```

**Note**: See [DOCKER_SETUP.md](../DOCKER_SETUP.md) for detailed Docker setup instructions and .env file placement.

#### Option 2: Manual Installation

```bash
# Clone the repository
git clone https://github.com/michalkoterba/f1-nzb-scraper.git
cd f1-nzb-scraper

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .

# Copy and configure environment file
cp config/.env.example .env
# Edit .env with your configuration

# Run the application
f1-nzb-scraper
```

## Configuration

All configuration is done via environment variables in the `.env` file.

### Required Configuration

```env
# OpenRouter API
OPENROUTER_API_KEY=sk-or-your-api-key-here

# Sonarr
SONARR_URL=http://192.168.1.100:8989
SONARR_API_KEY=your-sonarr-api-key-here
SONARR_SERIES_ID=5

# NZBGet
NZBGET_HOST=192.168.1.100
NZBGET_PORT=6789
NZBGET_USERNAME=user
NZBGET_PASSWORD=password

# RSS Feed
RSS_URL=https://nzbfinder.ws/rss/category?id=5060&dl=1&api_token=your-token-here
```

### Optional Configuration

```env
# Scheduling (default: 15 minutes)
SCRAPE_INTERVAL_MINUTES=15

# Logging (default: INFO)
LOG_LEVEL=INFO

# Retry Logic
MAX_RETRIES=3
RETRY_DELAY_SECONDS=5
```

See `config/.env.example` for all available options.

## How It Works

1. **Scheduled Scraping**: The daemon wakes up at regular intervals (default: 15 minutes)
2. **RSS Parsing**: Fetches and parses the NZBFinder RSS feed
3. **Formula1 Filtering**: Filters items to only Formula 1 content
4. **Duplicate Check**: Skips items that have already been processed
5. **Sonarr Query**: Gets list of monitored episodes without files
6. **AI Matching**: Uses OpenRouter LLM to match the release to an episode
7. **Upload**: If matched, uploads to NZBGet with episode metadata
8. **Storage**: Records the processing result for future reference
9. **Post-Processing**: After download, NZBGet script renames, moves file to Sonarr library, and triggers rescan

See [NZBGET_POSTPROCESSING.md](NZBGET_POSTPROCESSING.md) for detailed setup instructions.

## Project Structure

```
Formula1-NZB-Scraper/
├── src/f1_nzb_scraper/     # Main application code
│   ├── main.py             # Daemon entry point
│   ├── config.py           # Configuration loader
│   ├── models.py           # Data models
│   ├── scrapers/           # RSS scraping modules
│   ├── matchers/           # AI matching modules
│   ├── services/           # External service integrations
│   └── utils/              # Utility functions
├── postprocess/            # NZBGet post-processing scripts
│   └── formula1_post_processor.py
├── config/                 # Configuration files
│   └── .env.example        # Environment template
├── data/                   # JSON storage (created at runtime)
├── logs/                   # Application logs (created at runtime)
├── docs/                   # Documentation
├── tests/                  # Original test files
├── Dockerfile              # Docker image definition
├── docker-compose.yaml     # Docker Compose configuration
├── requirements.txt        # Python dependencies
└── setup.py                # Package setup
```

## Documentation

- **[DOCKER_SETUP.md](../DOCKER_SETUP.md)**: Quick Docker setup guide and .env file placement
- **[SETUP.md](SETUP.md)**: Detailed setup instructions
- **[NZBGET_POSTPROCESSING.md](NZBGET_POSTPROCESSING.md)**: NZBGet post-processing script configuration
- **[DEPLOYMENT.md](DEPLOYMENT.md)**: Deployment guide for Ubuntu server
- **[API.md](API.md)**: Module and API documentation
- **[DUPLICATE_PREVENTION.md](DUPLICATE_PREVENTION.md)**: How duplicate downloads are prevented
- **[Claude.md](../Claude.md)**: Project context for Claude Code

## Logging

Logs are written to both console (stdout) and file (`logs/f1_nzb_scraper.log`).

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General operational messages (default)
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failures
- **CRITICAL**: Critical errors requiring immediate attention

### Example Logs

```
2025-01-15 14:30:00 - INFO - Starting new scrape cycle
2025-01-15 14:30:01 - INFO - Fetching RSS feed from: https://nzbfinder.ws/...
2025-01-15 14:30:02 - INFO - Successfully parsed 26 items from RSS feed
2025-01-15 14:30:02 - INFO - Filtered 8 Formula1 items from 26 total items
2025-01-15 14:30:03 - INFO - Processing: Formula1.2025.R01.Bahrain.Race.1080p
2025-01-15 14:30:04 - INFO - Matched to S2025E01
2025-01-15 14:30:05 - INFO - Successfully added to NZBGet
```

## Troubleshooting

### No items found in RSS feed
- Check your RSS URL and API token
- Verify network connectivity to nzbfinder.ws
- Check logs for HTTP errors

### AI not matching episodes
- Verify OpenRouter API key is valid
- Check API balance/quota
- Review episode titles in Sonarr

### Upload failures to NZBGet
- Verify NZBGet credentials
- Check network connectivity
- Ensure NZBGet is running and accessible

### Sonarr errors
- Verify Sonarr API key
- Check series ID is correct
- Ensure Sonarr is accessible

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **pyarr**: For the excellent Sonarr API client
- **OpenRouter**: For providing AI-powered matching capabilities
- **NZBFinder**: For reliable NZB indexing

## Support

For issues, questions, or feature requests, please open an issue on GitHub.

## Version

Current version: 1.0.0

## Roadmap

- [ ] Web UI dashboard
- [ ] 4K upgrade functionality
- [ ] Error notification system (email/webhooks)
- [ ] Statistics and reporting
- [ ] Support for multiple series
- [ ] Custom matching rules