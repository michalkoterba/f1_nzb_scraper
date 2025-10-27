"""
RSS feed parser for NZB releases.
Auto-detects namespaces and parses feed items.
"""
import requests
import xml.etree.ElementTree as ET
import re
from typing import List, Dict, Any, Optional
import time

from ..models import RSSItem, RSSEnclosure
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


def _get_namespaces(xml_content: str) -> Dict[str, str]:
    """
    Extracts all namespace definitions from the root element of an XML document.

    This allows for dynamic handling of XML files with different namespaces.

    Args:
        xml_content: A string containing the XML data.

    Returns:
        A dictionary mapping namespace prefixes to their URIs.
    """
    # Use a regular expression to find all xmlns attributes in the root tag
    namespace_pattern = re.compile(r'\sxmlns:(\w+)="([^"]+)"')
    root_tag_match = re.search(r'<(\w*:[^>]+|[^>]+)>', xml_content)

    if not root_tag_match:
        return {}

    root_tag = root_tag_match.group(0)
    namespaces = dict(namespace_pattern.findall(root_tag))
    return namespaces


def parse_rss_feed(url: str, timeout: int = 15, max_retries: int = None) -> List[RSSItem]:
    """
    Fetches an RSS feed from a URL, auto-detects namespaces, and parses items.

    Args:
        url: The full URL of the RSS feed, including any API keys.
        timeout: The timeout in seconds for the web request.
        max_retries: Maximum number of retry attempts (uses Config.MAX_RETRIES if None).

    Returns:
        A list of RSSItem objects. Returns an empty list if an error occurs.
    """
    if max_retries is None:
        max_retries = Config.MAX_RETRIES

    retry_delay = Config.RETRY_DELAY_SECONDS

    for attempt in range(max_retries):
        try:
            logger.info(f"Fetching RSS feed (attempt {attempt + 1}/{max_retries})")
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()

            logger.info(f"Successfully fetched RSS feed")
            break

        except requests.exceptions.RequestException as e:
            logger.warning(f"Error fetching RSS feed (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                logger.error(f"Failed to fetch RSS feed after {max_retries} attempts")
                return []

    try:
        xml_content = response.text
        # Auto-detect namespaces from the raw XML string
        namespaces = _get_namespaces(xml_content)
        logger.debug(f"Detected namespaces: {namespaces}")

        root = ET.fromstring(response.content)

        all_items: List[RSSItem] = []

        # Iterate through each <item> element in the channel
        for item_element in root.findall('./channel/item'):
            item_data: Dict[str, Any] = {}

            # Extract standard tags by iterating through the item's children
            for child in item_element:
                # Clean up tag name by removing namespace URIs if present
                tag_name = child.tag.split('}')[-1]

                # Special handling for enclosure tag to get its attributes
                if tag_name == 'enclosure' and child.attrib:
                    item_data['enclosure'] = {
                        'url': child.get('url'),
                        'length': child.get('length', '0'),
                        'type': child.get('type', '')
                    }
                else:
                    item_data[tag_name] = child.text or ''

            # Extract data from namespaced attributes (e.g., nntmux:attr)
            for prefix, uri in namespaces.items():
                # ElementTree uses {uri}prefix format for findall
                for attr in item_element.findall(f'{{{uri}}}attr'):
                    name = attr.get('name')
                    value: Optional[Any] = attr.get('value', '')

                    if name:
                        item_data[name] = value

            # Create RSSItem object
            if item_data and 'enclosure' in item_data:
                try:
                    rss_item = RSSItem(
                        title=item_data.get('title', ''),
                        guid=item_data.get('guid', ''),
                        link=item_data.get('link', ''),
                        comments=item_data.get('comments', ''),
                        pub_date=item_data.get('pubDate', ''),
                        category=item_data.get('category', ''),
                        description=item_data.get('description', ''),
                        enclosure=RSSEnclosure(**item_data['enclosure']),
                        size=item_data.get('size', ''),
                        files=item_data.get('files', ''),
                        grabs=item_data.get('grabs', ''),
                        password=item_data.get('password', '')
                    )
                    all_items.append(rss_item)
                except Exception as e:
                    logger.warning(f"Error creating RSSItem from data: {e}")
                    continue

        logger.info(f"Successfully parsed {len(all_items)} items from RSS feed")
        return all_items

    except ET.ParseError as e:
        logger.error(f"Error parsing XML: {e}")
        return []
    except Exception as e:
        logger.error(f"An unexpected error occurred while parsing: {e}", exc_info=True)
        return []


def filter_formula1_items(items: List[RSSItem]) -> List[RSSItem]:
    """
    Filter RSS items to only include Formula1 content.

    Args:
        items: List of RSSItem objects.

    Returns:
        Filtered list containing only Formula1 items.
    """
    f1_items = [item for item in items if 'formula1' in item.title.lower()]
    logger.info(f"Filtered {len(f1_items)} Formula1 items from {len(items)} total items")
    return f1_items