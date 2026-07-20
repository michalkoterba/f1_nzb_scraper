"""
Configuration module for F1 NZB Scraper.
Loads all settings from environment variables.
"""
import os
from dotenv import load_dotenv

# Load .env file from the project root
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # OpenRouter API Configuration
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
    OPENROUTER_BASE_URL = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
    OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-v4-flash')

    # Sonarr Configuration
    SONARR_URL = os.getenv('SONARR_URL')
    SONARR_API_KEY = os.getenv('SONARR_API_KEY')
    SONARR_SERIES_ID = int(os.getenv('SONARR_SERIES_ID', '5'))

    # NZBGet Configuration
    NZBGET_HOST = os.getenv('NZBGET_HOST', '192.168.1.100')
    NZBGET_PORT = int(os.getenv('NZBGET_PORT', '6789'))
    NZBGET_USERNAME = os.getenv('NZBGET_USERNAME', 'user')
    NZBGET_PASSWORD = os.getenv('NZBGET_PASSWORD', 'password')
    NZBGET_CATEGORY = os.getenv('NZBGET_CATEGORY', 'Formula1')

    # RSS Feed Configuration
    RSS_URL = os.getenv('RSS_URL')

    # Scheduling Configuration
    SCRAPE_INTERVAL_MINUTES = int(os.getenv('SCRAPE_INTERVAL_MINUTES', '60'))

    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/f1_nzb_scraper.log')

    # Storage Configuration
    DATA_DIR = os.getenv('DATA_DIR', 'data')
    NZB_ITEMS_FILE = os.getenv('NZB_ITEMS_FILE', 'data/nzb_items.json')

    # Retry Configuration
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
    RETRY_DELAY_SECONDS = int(os.getenv('RETRY_DELAY_SECONDS', '5'))

    @classmethod
    def validate(cls):
        """Validate that all required configuration is present."""
        required_vars = [
            ('OPENROUTER_API_KEY', cls.OPENROUTER_API_KEY),
            ('SONARR_URL', cls.SONARR_URL),
            ('SONARR_API_KEY', cls.SONARR_API_KEY),
            ('RSS_URL', cls.RSS_URL),
        ]

        missing = [var_name for var_name, var_value in required_vars if not var_value]

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                f"Please check your .env file."
            )

    @classmethod
    def get_nzbget_url(cls):
        """Get the full NZBGet XMLRPC URL."""
        return f"http://{cls.NZBGET_USERNAME}:{cls.NZBGET_PASSWORD}@{cls.NZBGET_HOST}:{cls.NZBGET_PORT}/xmlrpc"