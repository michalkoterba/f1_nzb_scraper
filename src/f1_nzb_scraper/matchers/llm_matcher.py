"""
LLM-based episode matcher.
Uses OpenRouter API to intelligently match filenames to episode metadata.
"""
import json
import time
from typing import List, Dict, Any
from openai import OpenAI

from ..models import SonarrEpisode, EpisodeMatch
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger()


class LLMMatcher:
    """Episode matcher using LLM API via OpenRouter."""

    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        """
        Initialize LLM matcher.

        Args:
            api_key: OpenRouter API key (uses Config if not provided)
            base_url: OpenRouter API base URL (uses Config if not provided)
            model: Model name (uses Config if not provided)
        """
        self.api_key = api_key or Config.OPENROUTER_API_KEY
        self.base_url = base_url or Config.OPENROUTER_BASE_URL
        self.model = model or Config.OPENROUTER_MODEL

        if not self.api_key:
            raise ValueError("OpenRouter API key is required")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        logger.info("LLM matcher initialized")

    def match_episode(
        self,
        filename: str,
        episodes: List[SonarrEpisode],
        max_retries: int = None
    ) -> EpisodeMatch:
        """
        Match a filename to an episode using LLM.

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
        prompt = f"""You are an expert at matching F1 TV release filenames to Sonarr episode metadata.

F1 SESSION TYPES (match exactly):
- "Race" or "Grand Prix" or "GP" → Race episode
- "Qualifying" or "Quali" → Qualifying session (NOT Race!)
- "Sprint Qualifying" or "Sprint Quali" → Sprint Qualifying (NOT regular Qualifying!)
- "Sprint Race" or "Sprint" → Sprint Race
- "Practice 1" or "FP1" → Practice 1
- "Practice 2" or "FP2" → Practice 2
- "Practice 3" or "FP3" → Practice 3

CRITICAL RULES:
1. Extract the SESSION TYPE from the filename first
2. Match ONLY to episodes with the SAME session type in parentheses
3. "Qualifying" ≠ "Race" — these are different episodes!
4. "Sprint Qualifying" ≠ "Qualifying" — different sessions!

EXAMPLES:
Filename: "Formula1.2025.R01.Bahrain.Race.1080p"
→ Match to episode titled "Bahrain (Race)"

Filename: "Formula1.2025.R01.Bahrain.Qualifying.1080p"
→ Match to episode titled "Bahrain (Qualifying)"

Filename: "Formula1.2025.R05.Great.Britain.Sprint.Race.1080p"
→ Match to episode titled "Great Britain (Sprint Race)"

Filename: "Formula1.2025.R05.Great.Britain.Sprint.Qualifying.1080p"
→ Match to episode titled "Great Britain (Sprint Qualifying)"

Available episodes:
{json.dumps(episodes_data, indent=2)}

Filename to match: "{filename}"

Respond ONLY with JSON in this exact format:
{{"season_number": N, "episode_number": N}} OR {{"season_number": false, "episode_number": false}}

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
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )

                result = response.choices[0].message.content.strip()
                logger.debug(f"LLM response: {result}")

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
                logger.warning(f"Unexpected response format from LLM: {match_data}")
                return EpisodeMatch(
                    season_number=None,
                    episode_number=None,
                    matched=False
                )

            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse LLM response: {e}")
                return EpisodeMatch(
                    season_number=None,
                    episode_number=None,
                    matched=False
                )

            except Exception as e:
                logger.warning(f"Error calling LLM API (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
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


def match_episode_with_llm(
    filename: str,
    episodes: List[SonarrEpisode],
    api_key: str = None
) -> EpisodeMatch:
    """
    Convenience function to match episode using LLM.

    Args:
        filename: Filename to match
        episodes: List of available episodes
        api_key: Optional API key (uses Config if not provided)

    Returns:
        EpisodeMatch object
    """
    matcher = LLMMatcher(api_key=api_key)
    return matcher.match_episode(filename, episodes)
