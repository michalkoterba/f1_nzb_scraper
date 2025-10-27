"""
Storage service for persisting NZB item data to JSON.
"""
import json
import os
from typing import List, Optional, Dict, Any

from ..models import NZBItem, RSSItem
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


class StorageService:
    """Service for storing and retrieving NZB items from JSON file."""

    def __init__(self, file_path: str = None):
        """
        Initialize storage service.

        Args:
            file_path: Path to JSON storage file (uses Config if not provided)
        """
        self.file_path = file_path or Config.NZB_ITEMS_FILE

        # Ensure data directory exists
        data_dir = os.path.dirname(self.file_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)
            logger.info(f"Created data directory: {data_dir}")

        logger.info(f"Storage service initialized: {self.file_path}")

    def _normalize_keys(self, item_dict: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize dictionary keys from camelCase to snake_case.
        Handles compatibility with old test data format.

        Args:
            item_dict: Dictionary with potentially camelCase keys

        Returns:
            Dictionary with snake_case keys
        """
        key_mapping = {
            'pubDate': 'pub_date',
            'added_to_nzbget': 'added_to_nzbget',
            'processed_at': 'processed_at'
        }

        normalized = {}
        for key, value in item_dict.items():
            # Use mapping if available, otherwise keep original key
            new_key = key_mapping.get(key, key)
            normalized[new_key] = value

        return normalized

    def load_items(self) -> List[NZBItem]:
        """
        Load all NZB items from storage.

        Returns:
            List of NZBItem objects
        """
        if not os.path.exists(self.file_path):
            logger.debug(f"Storage file does not exist yet: {self.file_path}")
            return []

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    logger.debug("Storage file is empty")
                    return []

                data = json.loads(content)

                # Normalize to list
                if isinstance(data, list):
                    items_data = data
                else:
                    items_data = [data]

                # Convert to NZBItem objects
                items = []
                for item_dict in items_data:
                    if isinstance(item_dict, dict):
                        # Handle old camelCase format from test files
                        normalized_dict = self._normalize_keys(item_dict)
                        items.append(NZBItem(**normalized_dict))

                logger.info(f"Loaded {len(items)} items from storage")
                return items

        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON from storage: {e}")
            return []
        except Exception as e:
            logger.error(f"Error loading items from storage: {e}", exc_info=True)
            return []

    def save_item(
        self,
        rss_item: RSSItem,
        added_to_nzbget: bool,
        reason: str = ""
    ) -> Optional[NZBItem]:
        """
        Save an NZB item to storage if it doesn't already exist.

        Args:
            rss_item: RSS item to save
            added_to_nzbget: Whether item was added to NZBGet
            reason: Reason for the action taken

        Returns:
            NZBItem if saved successfully, None if duplicate found
        """
        # Load existing items
        existing_items = self.load_items()

        # Check for duplicate by guid
        for item in existing_items:
            if item.guid == rss_item.guid:
                logger.info(f"Duplicate found for guid: {rss_item.guid}")
                return None

        # Create new NZBItem
        nzb_item = NZBItem.from_rss_item(rss_item, added_to_nzbget, reason)

        # Add to existing items
        existing_items.append(nzb_item)

        # Save back to file
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                items_data = [item.to_dict() for item in existing_items]
                json.dump(items_data, f, ensure_ascii=False, indent=2)

            logger.info(f"Saved new item: {nzb_item.title}")
            return nzb_item

        except Exception as e:
            logger.error(f"Error saving item to storage: {e}", exc_info=True)
            return None

    def update_item(self, guid: str, updates: Dict[str, Any]) -> bool:
        """
        Update an existing item in storage by guid.

        Args:
            guid: GUID of the item to update
            updates: Dictionary of fields to update

        Returns:
            True if updated successfully, False otherwise
        """
        if not os.path.exists(self.file_path):
            logger.warning(f"Storage file does not exist: {self.file_path}")
            return False

        # Load existing items
        existing_items = self.load_items()

        # Find and update the item
        updated = False
        for item in existing_items:
            if item.guid == guid:
                # Update fields
                for key, value in updates.items():
                    if hasattr(item, key):
                        setattr(item, key, value)
                updated = True
                logger.info(f"Updated item with guid: {guid}")
                break

        if not updated:
            logger.warning(f"No item found with guid: {guid}")
            return False

        # Save back to file
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                items_data = [item.to_dict() for item in existing_items]
                json.dump(items_data, f, ensure_ascii=False, indent=2)

            return True

        except Exception as e:
            logger.error(f"Error updating item in storage: {e}", exc_info=True)
            return False

    def item_exists(self, guid: str) -> bool:
        """
        Check if an item with the given guid exists in storage.

        Args:
            guid: GUID to check

        Returns:
            True if item exists, False otherwise
        """
        existing_items = self.load_items()
        return any(item.guid == guid for item in existing_items)


def save_nzb_item(
    rss_item: RSSItem,
    added_to_nzbget: bool,
    reason: str = "",
    filename: str = None
) -> Optional[NZBItem]:
    """
    Convenience function to save an NZB item.

    Args:
        rss_item: RSS item to save
        added_to_nzbget: Whether item was added to NZBGet
        reason: Reason for the action
        filename: Storage file path (uses Config if not provided)

    Returns:
        NZBItem if saved, None if duplicate
    """
    storage = StorageService(file_path=filename)
    return storage.save_item(rss_item, added_to_nzbget, reason)