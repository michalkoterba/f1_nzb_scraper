"""
Main application daemon for Formula 1 NZB Scraper.
Runs continuously, scraping RSS feeds at regular intervals.
"""
import time
import schedule
import signal
import sys
from typing import List

from .config import Config
from .models import RSSItem, SonarrEpisode
from .scrapers.rss_parser import parse_rss_feed, filter_formula1_items
from .matchers.deepseek_matcher import DeepSeekMatcher
from .services.sonarr import SonarrService
from .services.nzbget import NZBGetService
from .services.storage import StorageService
from .utils.logger import setup_logger, get_logger



# Global flag for graceful shutdown
running = True


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    global running
    logger = get_logger()
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    running = False


def process_single_item(
    item: RSSItem,
    storage: StorageService,
    sonarr: SonarrService,
    matcher: DeepSeekMatcher,
    nzbget: NZBGetService
) -> bool:
    """
    Process a single RSS item through the complete workflow.

    Args:
        item: RSS item to process
        storage: Storage service instance
        sonarr: Sonarr service instance
        matcher: DeepSeek matcher instance
        nzbget: NZBGet service instance

    Returns:
        True if item was successfully uploaded to NZBGet, False otherwise
    """
    logger = get_logger()

    logger.info(f"Processing: {item.title}")

    # Check if already processed
    if storage.item_exists(item.guid):
        logger.info(f"Already processed: {item.title}")
        return False

    # Save as being processed (not yet added to NZBGet)
    saved_item = storage.save_item(item, added_to_nzbget=False, reason="Processing")
    if not saved_item:
        logger.warning(f"Failed to save item to storage: {item.title}")
        return False

    # Get monitored episodes without files from Sonarr
    logger.info("Fetching monitored episodes without files from Sonarr...")
    missing_episodes = sonarr.get_monitored_episodes_without_files()

    if not missing_episodes:
        logger.info("No missing episodes found in Sonarr")
        storage.update_item(item.guid, {
            "added_to_nzbget": False,
            "reason": "No missing episodes in Sonarr"
        })
        return False

    # Match episode using DeepSeek
    logger.info(f"Matching episode with DeepSeek: {item.title}")
    match_result = matcher.match_episode(item.title, missing_episodes)

    if not match_result.is_valid:
        logger.info(f"No match found for: {item.title}")
        storage.update_item(item.guid, {
            "added_to_nzbget": False,
            "reason": "AI could not match to any episode"
        })
        return False

    logger.info(f"Matched to S{match_result.season_number}E{match_result.episode_number}")

    # Upload to NZBGet
    logger.info(f"Uploading to NZBGet: {item.title}")
    pp_parameters = [
        ('series_id', str(Config.SONARR_SERIES_ID)),
        ('season_number', str(match_result.season_number)),
        ('episode_number', str(match_result.episode_number))
    ]

    success = nzbget.upload_nzb(
        nzb_link=item.link,
        nzb_filename=item.title,
        pp_parameters=pp_parameters
    )

    if success:
        logger.info(f"Successfully added to NZBGet: {item.title}")
        storage.update_item(item.guid, {
            "added_to_nzbget": True,
            "reason": f"Matched and uploaded: S{match_result.season_number}E{match_result.episode_number}"
        })
        return True
    else:
        logger.error(f"Failed to upload to NZBGet: {item.title}")
        storage.update_item(item.guid, {
            "added_to_nzbget": False,
            "reason": "Failed to upload to NZBGet"
        })
        return False


def scrape_and_process() -> None:
    """
    Main scraping and processing function.
    Fetches RSS feed and processes all Formula 1 items.
    """
    logger = get_logger()

    try:
        logger.info("=" * 80)
        logger.info("Starting new scrape cycle")
        logger.info("=" * 80)

        # Initialize services
        storage = StorageService()
        sonarr = SonarrService()
        matcher = DeepSeekMatcher()
        nzbget = NZBGetService()

        # Parse RSS feed
        logger.info(f"Fetching RSS feed from: {Config.RSS_URL}")
        all_items = parse_rss_feed(Config.RSS_URL)

        if not all_items:
            logger.warning("No items found in RSS feed")
            return

        # Filter Formula 1 items
        f1_items = filter_formula1_items(all_items)

        if not f1_items:
            logger.info("No Formula 1 items found in feed")
            return

        logger.info(f"Processing {len(f1_items)} Formula 1 items")

        # Process each item
        for item in f1_items:
            if not running:
                logger.info("Shutdown signal received, stopping processing")
                break

            try:
                uploaded = process_single_item(item, storage, sonarr, matcher, nzbget)

                # Stop processing if item was successfully uploaded
                if uploaded:
                    logger.info("Episode successfully uploaded to NZBGet, stopping this cycle")
                    logger.info("Remaining items will be processed in next cycle after Sonarr scans the file")
                    break

            except Exception as e:
                logger.error(f"Error processing item '{item.title}': {e}", exc_info=True)
                # Continue processing other items
                continue

        logger.info("Scrape cycle completed")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"Error in scrape_and_process: {e}", exc_info=True)


def run_daemon() -> None:
    """
    Run the application as a daemon with scheduled scraping.
    """
    logger = get_logger()

    logger.info("=" * 80)
    logger.info("Formula 1 NZB Scraper - Starting Daemon")
    logger.info("=" * 80)
    logger.info(f"Scrape interval: {Config.SCRAPE_INTERVAL_MINUTES} minutes")
    logger.info(f"RSS URL: {Config.RSS_URL}")
    logger.info(f"Sonarr: {Config.SONARR_URL}")
    logger.info(f"NZBGet: {Config.NZBGET_HOST}:{Config.NZBGET_PORT}")
    logger.info(f"Series ID: {Config.SONARR_SERIES_ID}")
    logger.info("=" * 80)

    # Setup signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Schedule the scraping job
    schedule.every(Config.SCRAPE_INTERVAL_MINUTES).minutes.do(scrape_and_process)

    # Run immediately on startup
    logger.info("Running initial scrape...")
    scrape_and_process()

    # Main loop
    logger.info("Entering main scheduling loop...")
    while running:
        schedule.run_pending()
        time.sleep(1)

    logger.info("Daemon shutting down...")


def main():
    """
    Main entry point for the application.
    """
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)

    # Setup logging
    logger = setup_logger(
        name='f1_nzb_scraper',
        log_file=Config.LOG_FILE,
        log_level=Config.LOG_LEVEL
    )

    # Run the daemon
    try:
        run_daemon()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()