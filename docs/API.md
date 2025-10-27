# Formula 1 NZB Scraper - API Documentation

This document provides detailed documentation for all modules, classes, and functions in the Formula 1 NZB Scraper application.

## Table of Contents

1. [Configuration](#configuration)
2. [Data Models](#data-models)
3. [Scrapers](#scrapers)
4. [Matchers](#matchers)
5. [Services](#services)
6. [Utilities](#utilities)
7. [Main Application](#main-application)

## Configuration

### Module: `f1_nzb_scraper.config`

#### Class: `Config`

Central configuration class that loads all settings from environment variables.

**Class Attributes:**

| Attribute | Type | Description | Default |
|-----------|------|-------------|---------|
| `DEEPSEEK_API_KEY` | `str` | DeepSeek API key | Required |
| `DEEPSEEK_BASE_URL` | `str` | DeepSeek API base URL | `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | `str` | Model name | `deepseek-chat` |
| `SONARR_URL` | `str` | Sonarr instance URL | Required |
| `SONARR_API_KEY` | `str` | Sonarr API key | Required |
| `SONARR_SERIES_ID` | `int` | Formula 1 series ID | `5` |
| `NZBGET_HOST` | `str` | NZBGet host | `192.168.1.100` |
| `NZBGET_PORT` | `int` | NZBGet port | `6789` |
| `NZBGET_USERNAME` | `str` | NZBGet username | `user` |
| `NZBGET_PASSWORD` | `str` | NZBGet password | `password` |
| `NZBGET_CATEGORY` | `str` | Download category | `Formula1` |
| `RSS_URL` | `str` | RSS feed URL | Required |
| `SCRAPE_INTERVAL_MINUTES` | `int` | Scrape interval | `15` |
| `LOG_LEVEL` | `str` | Logging level | `INFO` |
| `LOG_FILE` | `str` | Log file path | `logs/f1_nzb_scraper.log` |
| `DATA_DIR` | `str` | Data directory | `data` |
| `NZB_ITEMS_FILE` | `str` | NZB items JSON file | `data/nzb_items.json` |
| `MAX_RETRIES` | `int` | Maximum retry attempts | `3` |
| `RETRY_DELAY_SECONDS` | `int` | Initial retry delay | `5` |

**Methods:**

##### `validate() -> None`
Validates that all required configuration is present. Raises `ValueError` if any required variables are missing.

**Example:**
```python
from f1_nzb_scraper.config import Config

Config.validate()  # Raises ValueError if config invalid
```

##### `get_nzbget_url() -> str`
Returns the complete NZBGet XMLRPC URL with credentials.

**Returns:** `str` - Full XMLRPC URL

**Example:**
```python
url = Config.get_nzbget_url()
# Returns: "http://user:password@192.168.1.100:6789/xmlrpc"
```

## Data Models

### Module: `f1_nzb_scraper.models`

#### Class: `RSSEnclosure`

Represents an RSS feed enclosure (attached file).

**Attributes:**
- `url` (`str`): URL to the enclosure
- `length` (`str`): Size of the enclosure
- `type` (`str`): MIME type

#### Class: `RSSItem`

Represents an item from the RSS feed.

**Attributes:**
- `title` (`str`): Item title
- `guid` (`str`): Unique identifier
- `link` (`str`): Link to the item/NZB
- `comments` (`str`): Comments URL
- `pub_date` (`str`): Publication date
- `category` (`str`): Category
- `description` (`str`): Description
- `enclosure` (`RSSEnclosure`): Attached file info
- `size` (`str`): File size
- `files` (`str`): Number of files
- `grabs` (`str`): Download count
- `password` (`str`): Password (if any)

**Methods:**

##### `to_dict() -> Dict[str, Any]`
Converts the RSS item to a dictionary.

#### Class: `NZBItem`

Represents a processed NZB item with status tracking.

**Attributes:**
All RSSItem attributes plus:
- `added_to_nzbget` (`bool`): Whether uploaded to NZBGet
- `reason` (`str`): Reason for the action taken
- `processed_at` (`Optional[str]`): Processing timestamp

**Methods:**

##### `from_rss_item(rss_item: RSSItem, added: bool, reason: str) -> NZBItem`
Class method to create NZBItem from RSSItem.

##### `to_dict() -> Dict[str, Any]`
Converts the NZB item to a dictionary.

#### Class: `SonarrEpisode`

Represents an episode from Sonarr.

**Attributes:**
- `id` (`int`): Episode ID
- `series_id` (`int`): Series ID
- `season_number` (`int`): Season number
- `episode_number` (`int`): Episode number
- `title` (`str`): Episode title
- `air_date` (`str`): Air date
- `monitored` (`bool`): Whether monitored
- `has_file` (`bool`): Whether file exists

**Methods:**

##### `from_dict(data: Dict[str, Any]) -> SonarrEpisode`
Creates instance from dictionary.

#### Class: `EpisodeMatch`

Represents a matching result from AI.

**Attributes:**
- `season_number` (`Optional[int]`): Matched season
- `episode_number` (`Optional[int]`): Matched episode
- `matched` (`bool`): Whether a match was found

**Properties:**

##### `is_valid -> bool`
Returns True if the match is valid (matched and has both numbers).

## Scrapers

### Module: `f1_nzb_scraper.scrapers.rss_parser`

#### Function: `parse_rss_feed(url: str, timeout: int = 15, max_retries: int = None) -> List[RSSItem]`

Fetches and parses an RSS feed.

**Parameters:**
- `url` (`str`): RSS feed URL
- `timeout` (`int`): Request timeout in seconds
- `max_retries` (`int`): Maximum retry attempts

**Returns:** `List[RSSItem]` - Parsed RSS items

**Example:**
```python
from f1_nzb_scraper.scrapers.rss_parser import parse_rss_feed

items = parse_rss_feed("https://nzbfinder.ws/rss/...")
print(f"Found {len(items)} items")
```

#### Function: `filter_formula1_items(items: List[RSSItem]) -> List[RSSItem]`

Filters RSS items to only Formula 1 content.

**Parameters:**
- `items` (`List[RSSItem]`): All RSS items

**Returns:** `List[RSSItem]` - Filtered Formula 1 items

## Matchers

### Module: `f1_nzb_scraper.matchers.deepseek_matcher`

#### Class: `DeepSeekMatcher`

AI-powered episode matcher using DeepSeek LLM.

**Constructor:**
```python
DeepSeekMatcher(api_key: str = None, base_url: str = None, model: str = None)
```

**Parameters:**
- `api_key` (`str`): DeepSeek API key (uses Config if None)
- `base_url` (`str`): API base URL (uses Config if None)
- `model` (`str`): Model name (uses Config if None)

**Methods:**

##### `match_episode(filename: str, episodes: List[SonarrEpisode], max_retries: int = None) -> EpisodeMatch`

Matches a filename to an episode using AI.

**Parameters:**
- `filename` (`str`): Release filename to match
- `episodes` (`List[SonarrEpisode]`): Available episodes
- `max_retries` (`int`): Maximum retry attempts

**Returns:** `EpisodeMatch` - Matching result

**Example:**
```python
from f1_nzb_scraper.matchers.deepseek_matcher import DeepSeekMatcher

matcher = DeepSeekMatcher()
match = matcher.match_episode(
    "Formula1.2025.R01.Bahrain.Race.1080p",
    episodes
)

if match.is_valid:
    print(f"Matched to S{match.season_number}E{match.episode_number}")
```

#### Function: `match_episode_with_deepseek(filename: str, episodes: List[SonarrEpisode], api_key: str = None) -> EpisodeMatch`

Convenience function for episode matching.

## Services

### Module: `f1_nzb_scraper.services.sonarr`

#### Class: `SonarrService`

Service for interacting with Sonarr API.

**Constructor:**
```python
SonarrService(url: str = None, api_key: str = None)
```

**Methods:**

##### `get_monitored_episodes_without_files(series_id: int = None, max_retries: int = None) -> List[SonarrEpisode]`

Gets monitored episodes without files.

**Parameters:**
- `series_id` (`int`): Series ID (uses Config if None)
- `max_retries` (`int`): Maximum retry attempts

**Returns:** `List[SonarrEpisode]` - Missing episodes

##### `get_all_series(max_retries: int = None) -> List[dict]`

Gets all series from Sonarr.

**Returns:** `List[dict]` - Series information

**Example:**
```python
from f1_nzb_scraper.services.sonarr import SonarrService

sonarr = SonarrService()
missing = sonarr.get_monitored_episodes_without_files()
print(f"Found {len(missing)} missing episodes")
```

### Module: `f1_nzb_scraper.services.nzbget`

#### Class: `NZBGetService`

Service for uploading NZB files to NZBGet.

**Constructor:**
```python
NZBGetService(host: str = None, port: int = None, username: str = None, password: str = None)
```

**Methods:**

##### `upload_nzb(nzb_link: str, nzb_filename: str, category: str = None, pp_parameters: List[Tuple[str, str]] = None, dupe_mode: str = "SCORE", priority: int = 0, max_retries: int = None) -> bool`

Uploads an NZB file to NZBGet.

**Parameters:**
- `nzb_link` (`str`): URL to download NZB from
- `nzb_filename` (`str`): Name for the download
- `category` (`str`): Download category
- `pp_parameters` (`List[Tuple[str, str]]`): Post-processing parameters
- `dupe_mode` (`str`): Duplicate handling mode
- `priority` (`int`): Download priority
- `max_retries` (`int`): Maximum retry attempts

**Returns:** `bool` - True if successful

**Example:**
```python
from f1_nzb_scraper.services.nzbget import NZBGetService

nzbget = NZBGetService()
success = nzbget.upload_nzb(
    nzb_link="https://...",
    nzb_filename="Formula1.2025.R01.Race",
    pp_parameters=[('season_number', '2025'), ('episode_number', '1')]
)
```

#### Function: `upload_nzb_to_nzbget(nzb_link: str, nzb_filename: str, category: str = None, pp_parameters: List[Tuple[str, str]] = None, season_number: int = None, episode_number: int = None, series_id: int = None) -> bool`

Convenience function for uploading with episode metadata.

### Module: `f1_nzb_scraper.services.storage`

#### Class: `StorageService`

Service for persisting NZB items to JSON.

**Constructor:**
```python
StorageService(file_path: str = None)
```

**Methods:**

##### `load_items() -> List[NZBItem]`

Loads all NZB items from storage.

**Returns:** `List[NZBItem]` - All stored items

##### `save_item(rss_item: RSSItem, added_to_nzbget: bool, reason: str = "") -> Optional[NZBItem]`

Saves an item if it doesn't already exist.

**Parameters:**
- `rss_item` (`RSSItem`): Item to save
- `added_to_nzbget` (`bool`): Upload status
- `reason` (`str`): Reason for action

**Returns:** `Optional[NZBItem]` - Saved item or None if duplicate

##### `update_item(guid: str, updates: Dict[str, Any]) -> bool`

Updates an existing item.

**Parameters:**
- `guid` (`str`): GUID of item to update
- `updates` (`Dict[str, Any]`): Fields to update

**Returns:** `bool` - True if successful

##### `item_exists(guid: str) -> bool`

Checks if an item exists.

**Returns:** `bool` - True if item exists

**Example:**
```python
from f1_nzb_scraper.services.storage import StorageService

storage = StorageService()
item = storage.save_item(rss_item, added_to_nzbget=True, reason="Matched and uploaded")

if item:
    print(f"Saved: {item.title}")
else:
    print("Duplicate item")
```

## Utilities

### Module: `f1_nzb_scraper.utils.logger`

#### Function: `setup_logger(name: str = 'f1_nzb_scraper', log_file: str = None, log_level: str = 'INFO', max_bytes: int = 10485760, backup_count: int = 5) -> logging.Logger`

Sets up a logger with file and console handlers.

**Parameters:**
- `name` (`str`): Logger name
- `log_file` (`str`): Log file path
- `log_level` (`str`): Logging level
- `max_bytes` (`int`): Max log file size before rotation
- `backup_count` (`int`): Number of backup files to keep

**Returns:** `logging.Logger` - Configured logger

**Example:**
```python
from f1_nzb_scraper.utils.logger import setup_logger

logger = setup_logger(
    name='my_app',
    log_file='logs/my_app.log',
    log_level='DEBUG'
)

logger.info("Application started")
```

#### Function: `get_logger(name: str = 'f1_nzb_scraper') -> logging.Logger`

Gets an existing logger instance.

**Returns:** `logging.Logger` - Logger instance

## Main Application

### Module: `f1_nzb_scraper.main`

#### Function: `scrape_and_process() -> None`

Main scraping and processing function. Orchestrates the complete workflow:
1. Fetch RSS feed
2. Filter Formula 1 items
3. Process each item
4. Match with AI
5. Upload to NZBGet
6. Track in storage

#### Function: `run_daemon() -> None`

Runs the application as a daemon with scheduled scraping. Handles:
- Signal handling for graceful shutdown
- Scheduled execution
- Initial run on startup
- Continuous operation

#### Function: `main() -> None`

Main entry point for the application. Handles:
- Configuration validation
- Logger setup
- Daemon execution
- Error handling

**Example:**
```python
from f1_nzb_scraper.main import main

if __name__ == "__main__":
    main()
```

## Error Handling

All modules implement comprehensive error handling with:

- **Retry Logic**: Exponential backoff for transient failures
- **Logging**: Detailed error messages with context
- **Graceful Degradation**: Continue processing after individual failures
- **Exception Catching**: Broad exception handling to prevent crashes

## Type Hints

All functions and methods include type hints for better IDE support and type checking.

## Testing

Original test files preserved in `tests/` directory for reference and manual testing.

## Extension Points

### Adding New Scrapers

1. Create module in `scrapers/`
2. Implement parse function returning `List[RSSItem]`
3. Use in main workflow

### Adding New Matchers

1. Create module in `matchers/`
2. Implement match function returning `EpisodeMatch`
3. Update main workflow to use new matcher

### Adding New Services

1. Create module in `services/`
2. Implement service class with required methods
3. Integrate in main workflow

## Performance Considerations

- **Caching**: Consider caching Sonarr episode lists
- **Rate Limiting**: Respect API rate limits
- **Batching**: Process items in batches for efficiency
- **Async**: Consider asyncio for concurrent operations

## Security Notes

- All API keys loaded from environment
- No hardcoded secrets
- Secure file permissions for .env
- HTTPS for all external API calls