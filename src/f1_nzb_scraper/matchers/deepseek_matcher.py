"""
DeepSeek AI-based episode matcher.
Uses LLM to intelligently match filenames to episode metadata.
"""
import json
import time
from typing import List, Dict, Any
from openai import OpenAI

from ..models import SonarrEpisode, EpisodeMatch
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


class DeepSeekMatcher:
    """Episode matcher using DeepSeek LLM API."""

    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        """
        Initialize DeepSeek matcher.

        Args:
            api_key: DeepSeek API key (uses Config if not provided)
            base_url: DeepSeek API base URL (uses Config if not provided)
            model: Model name (uses Config if not provided)
        """
        self.api_key = api_key or Config.DEEPSEEK_API_KEY
        self.base_url = base_url or Config.DEEPSEEK_BASE_URL
        self.model = model or Config.DEEPSEEK_MODEL

        if not self.api_key:
            raise ValueError("DeepSeek API key is required")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        logger.info("DeepSeek matcher initialized")

    def match_episode(
        self,
        filename: str,
        episodes: List[SonarrEpisode],
        max_retries: int = None
    ) -> EpisodeMatch:
        """
        Match a filename to an episode using DeepSeek AI.

        Args:
            filename: The filename to match
            episodes: List of available episodes
            max_retries: Maximum retry attempts (uses Config if not provided)

        Returns:
            EpisodeMatch object with matching result
        """
        if max_retries is None:
            max_retries = Config.MAX_RETRIES

        # Convert episodes to JSON-serializable format
        episodes_data = [
            {
                'id': ep.id,
                'season_number': ep.season_number,
                'episode_number': ep.episode_number,
                'title': ep.title,
                'air_date': ep.air_date
            }
            for ep in episodes
        ]

        # Build detailed prompt for accurate matching
        prompt = f"""
You are an expert at matching TV episode filenames to episode metadata.
Match the filename to the most appropriate episode with high accuracy.

CRITICAL MATCHING RULES:
- Match exact event types (Qualifying, Race, Sprint Race, Practice, etc.)
- Do NOT match pre-race/post-race content with race events
- Do NOT match "Ted's Notebook" or similar analysis shows with the actual events
- Consider the complete event name and type
- Pay attention to subtle differences like "Sprint Qualifying" vs "Qualifying"

Available episodes:
{json.dumps(episodes_data, indent=2)}

Filename to match: "{filename}"

Analyze the filename and determine if it matches any episode. Consider:
1. Event type (Race, Qualifying, Sprint, Practice, etc.)
2. Grand Prix name and location
3. Session type specificity

Respond ONLY with JSON in this exact format:
{{"season_number": season_number, "episode_number": episode_number}} OR {{"season_number": false, "episode_number": false}}

If no confident match, return {{"season_number": false, "episode_number": false}}.
"""

        retry_delay = Config.RETRY_DELAY_SECONDS

        for attempt in range(max_retries):
            try:
                logger.debug(f"Matching filename '{filename}' (attempt {attempt + 1}/{max_retries})")

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a precise filename-episode matching assistant. Be extremely accurate and avoid false matches. Always return JSON in the specified format."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.1,  # Low temperature for consistent results
                    response_format={"type": "json_object"}
                )

                result = response.choices[0].message.content.strip()
                logger.debug(f"DeepSeek response: {result}")

                # Parse the response
                match_data = json.loads(result)

                if isinstance(match_data, dict):
                    season = match_data.get('season_number')
                    episode = match_data.get('episode_number')

                    # Check for false-like values
                    if season in [None, 'None', 'null', 'false', 'False', False]:
                        logger.info(f"No match found for filename: {filename}")
                        return EpisodeMatch(
                            season_number=None,
                            episode_number=None,
                            matched=False
                        )

                    # Valid match found
                    logger.info(f"Matched '{filename}' to S{season}E{episode}")
                    return EpisodeMatch(
                        season_number=int(season),
                        episode_number=int(episode),
                        matched=True
                    )

                # Unexpected response format
                logger.warning(f"Unexpected response format from DeepSeek: {match_data}")
                return EpisodeMatch(
                    season_number=None,
                    episode_number=None,
                    matched=False
                )

            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse DeepSeek response: {e}")
                return EpisodeMatch(
                    season_number=None,
                    episode_number=None,
                    matched=False
                )

            except Exception as e:
                logger.warning(f"Error calling DeepSeek API (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logger.error(f"Failed to match episode after {max_retries} attempts")
                    return EpisodeMatch(
                        season_number=None,
                        episode_number=None,
                        matched=False
                    )

        # Should not reach here, but return no match as fallback
        return EpisodeMatch(
            season_number=None,
            episode_number=None,
            matched=False
        )


def match_episode_with_deepseek(
    filename: str,
    episodes: List[SonarrEpisode],
    api_key: str = None
) -> EpisodeMatch:
    """
    Convenience function to match episode using DeepSeek.

    Args:
        filename: Filename to match
        episodes: List of available episodes
        api_key: Optional API key (uses Config if not provided)

    Returns:
        EpisodeMatch object
    """
    matcher = DeepSeekMatcher(api_key=api_key)
    return matcher.match_episode(filename, episodes)