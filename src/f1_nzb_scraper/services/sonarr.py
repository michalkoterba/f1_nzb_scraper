"""
Sonarr API service for managing TV series and episodes.
"""
import time
from typing import List, Optional
from pyarr import SonarrAPI

from ..models import SonarrEpisode
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


class SonarrService:
    """Service for interacting with Sonarr API."""

    def __init__(self, url: str = None, api_key: str = None):
        """
        Initialize Sonarr service.

        Args:
            url: Sonarr URL (uses Config if not provided)
            api_key: Sonarr API key (uses Config if not provided)
        """
        self.url = url or Config.SONARR_URL
        self.api_key = api_key or Config.SONARR_API_KEY

        if not self.url or not self.api_key:
            raise ValueError("Sonarr URL and API key are required")

        self.client = SonarrAPI(self.url, self.api_key)
        logger.info(f"Sonarr service initialized: {self.url}")

    def get_monitored_episodes_without_files(
        self,
        series_id: int = None,
        max_retries: int = None
    ) -> List[SonarrEpisode]:
        """
        Get monitored episodes from a series that don't have video files.

        Args:
            series_id: The ID of the series to check (uses Config if not provided)
            max_retries: Maximum retry attempts (uses Config if not provided)

        Returns:
            List of SonarrEpisode objects
        """
        if series_id is None:
            series_id = Config.SONARR_SERIES_ID

        if max_retries is None:
            max_retries = Config.MAX_RETRIES

        retry_delay = Config.RETRY_DELAY_SECONDS

        for attempt in range(max_retries):
            try:
                logger.info(f"Fetching monitored episodes without files for series {series_id} (attempt {attempt + 1}/{max_retries})")

                # Get all episodes for the series
                episodes = self.client.get_episode(series_id, series=True)

                # Filter episodes that are monitored and don't have video files
                missing_episodes = []
                for episode in episodes:
                    if episode.get('monitored') and not episode.get('hasFile'):
                        missing_episodes.append(
                            SonarrEpisode.from_dict(episode)
                        )

                logger.info(f"Found {len(missing_episodes)} monitored episodes without files")
                return missing_episodes

            except Exception as e:
                logger.warning(f"Error fetching episodes (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch episodes after {max_retries} attempts")
                    return []

        return []

    def get_all_series(self, max_retries: int = None) -> List[dict]:
        """
        Get all series from Sonarr.

        Args:
            max_retries: Maximum retry attempts (uses Config if not provided)

        Returns:
            List of series dictionaries
        """
        if max_retries is None:
            max_retries = Config.MAX_RETRIES

        retry_delay = Config.RETRY_DELAY_SECONDS

        for attempt in range(max_retries):
            try:
                logger.info(f"Fetching all series (attempt {attempt + 1}/{max_retries})")
                series_list = self.client.get_series()

                # Extract relevant information
                series_info = []
                for series in series_list:
                    series_info.append({
                        'id': series.get('id'),
                        'title': series.get('title'),
                        'year': series.get('year'),
                        'status': series.get('status'),
                        'monitored': series.get('monitored')
                    })

                logger.info(f"Found {len(series_info)} series")
                return series_info

            except Exception as e:
                logger.warning(f"Error fetching series (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    logger.error(f"Failed to fetch series after {max_retries} attempts")
                    return []

        return []


def get_monitored_episodes_without_files(
    series_id: int = None,
    sonarr_url: str = None,
    api_key: str = None
) -> List[SonarrEpisode]:
    """
    Convenience function to get monitored episodes without files.

    Args:
        series_id: Series ID (uses Config if not provided)
        sonarr_url: Sonarr URL (uses Config if not provided)
        api_key: API key (uses Config if not provided)

    Returns:
        List of SonarrEpisode objects
    """
    service = SonarrService(url=sonarr_url, api_key=api_key)
    return service.get_monitored_episodes_without_files(series_id=series_id)