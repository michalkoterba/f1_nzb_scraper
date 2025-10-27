"""
NZBGet API service for uploading NZB files.
"""
import base64
import time
import requests
from xmlrpc.client import ServerProxy
from typing import Optional, List, Tuple, Dict

from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


class NZBGetService:
    """Service for interacting with NZBGet API."""

    def __init__(
        self,
        host: str = None,
        port: int = None,
        username: str = None,
        password: str = None
    ):
        """
        Initialize NZBGet service.

        Args:
            host: NZBGet host (uses Config if not provided)
            port: NZBGet port (uses Config if not provided)
            username: NZBGet username (uses Config if not provided)
            password: NZBGet password (uses Config if not provided)
        """
        self.host = host or Config.NZBGET_HOST
        self.port = port or Config.NZBGET_PORT
        self.username = username or Config.NZBGET_USERNAME
        self.password = password or Config.NZBGET_PASSWORD

        # Handle localhost
        if self.host == "0.0.0.0":
            self.host = "127.0.0.1"

        self.rpc_url = f"http://{self.username}:{self.password}@{self.host}:{self.port}/xmlrpc"
        logger.info(f"NZBGet service initialized: {self.host}:{self.port}")

    def upload_nzb(
        self,
        nzb_link: str,
        nzb_filename: str,
        category: str = None,
        pp_parameters: Optional[List[Tuple[str, str]]] = None,
        dupe_mode: str = "SCORE",
        priority: int = 0,
        max_retries: int = None
    ) -> bool:
        """
        Upload an NZB file to NZBGet.

        Args:
            nzb_link: URL to download the NZB file from
            nzb_filename: Name for the NZB in the queue
            category: Download category (uses Config if not provided)
            pp_parameters: List of post-processing parameters as (key, value) tuples
            dupe_mode: Duplicate handling mode (SCORE, ALL, FORCE)
            priority: Download priority
            max_retries: Maximum retry attempts (uses Config if not provided)

        Returns:
            True if upload successful, False otherwise
        """
        if category is None:
            category = Config.NZBGET_CATEGORY

        if max_retries is None:
            max_retries = Config.MAX_RETRIES

        retry_delay = Config.RETRY_DELAY_SECONDS

        for attempt in range(max_retries):
            try:
                # Download the NZB file content
                logger.info(f"Downloading NZB content from link (attempt {attempt + 1}/{max_retries})")
                response = requests.get(nzb_link, timeout=30)
                response.raise_for_status()
                nzb_binary_content = response.content

                # Base64 encode the binary content
                nzb_content = base64.b64encode(nzb_binary_content).decode('utf-8')
                logger.debug("NZB content encoded successfully")

                # Create server connection
                server = ServerProxy(self.rpc_url)

                # Convert pp_parameters to the expected format
                pp_array = []
                if pp_parameters:
                    for key, value in pp_parameters:
                        pp_array.append({'Name': key, 'Value': str(value)})
                    logger.debug(f"Post-processing parameters: {pp_array}")

                # Call append with positional arguments
                logger.info(f"Uploading '{nzb_filename}' to NZBGet...")
                result = server.append(
                    nzb_filename,
                    nzb_content,
                    category,
                    priority,
                    False,  # add_to_top
                    False,  # add_paused
                    "",     # dupe_key
                    0,      # dupe_score
                    dupe_mode,
                    False,  # auto_category
                    pp_array
                )

                logger.info(f"Successfully added NZB to queue: {nzb_filename} (ID: {result})")
                return True

            except requests.exceptions.RequestException as e:
                logger.warning(f"Error downloading NZB file (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logger.error(f"Failed to download NZB after {max_retries} attempts")
                    return False

            except Exception as e:
                logger.warning(f"Error uploading to NZBGet (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    logger.error(f"Failed to upload NZB after {max_retries} attempts")
                    return False

        return False


def upload_nzb_to_nzbget(
    nzb_link: str,
    nzb_filename: str,
    category: str = None,
    pp_parameters: Optional[List[Tuple[str, str]]] = None,
    season_number: int = None,
    episode_number: int = None,
    series_id: int = None
) -> bool:
    """
    Convenience function to upload NZB to NZBGet with episode metadata.

    Args:
        nzb_link: URL to download the NZB file from
        nzb_filename: Name for the NZB in the queue
        category: Download category
        pp_parameters: Additional post-processing parameters
        season_number: Season number (added to pp_parameters)
        episode_number: Episode number (added to pp_parameters)
        series_id: Series ID (added to pp_parameters)

    Returns:
        True if successful, False otherwise
    """
    # Build pp_parameters with episode metadata
    if pp_parameters is None:
        pp_parameters = []

    if series_id is not None:
        pp_parameters.append(('series_id', str(series_id)))

    if season_number is not None:
        pp_parameters.append(('season_number', str(season_number)))

    if episode_number is not None:
        pp_parameters.append(('episode_number', str(episode_number)))

    service = NZBGetService()
    return service.upload_nzb(
        nzb_link=nzb_link,
        nzb_filename=nzb_filename,
        category=category,
        pp_parameters=pp_parameters
    )