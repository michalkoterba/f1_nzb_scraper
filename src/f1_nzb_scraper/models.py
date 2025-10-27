"""
Data models for F1 NZB Scraper.
"""
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class RSSEnclosure:
    """RSS feed enclosure (attached file) information."""
    url: str
    length: str
    type: str


@dataclass
class RSSItem:
    """RSS feed item representing an NZB release."""
    title: str
    guid: str
    link: str
    comments: str
    pub_date: str
    category: str
    description: str
    enclosure: RSSEnclosure
    size: str
    files: str
    grabs: str
    password: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'title': self.title,
            'guid': self.guid,
            'link': self.link,
            'comments': self.comments,
            'pubDate': self.pub_date,
            'category': self.category,
            'description': self.description,
            'enclosure': {
                'url': self.enclosure.url,
                'length': self.enclosure.length,
                'type': self.enclosure.type
            },
            'size': self.size,
            'files': self.files,
            'grabs': self.grabs,
            'password': self.password
        }


@dataclass
class NZBItem:
    """NZB item with processing status."""
    title: str
    guid: str
    link: str
    comments: str
    pub_date: str
    category: str
    description: str
    enclosure: Dict[str, str]
    size: str
    files: str
    grabs: str
    password: str
    added_to_nzbget: bool = False
    reason: str = ""
    processed_at: Optional[str] = None

    @classmethod
    def from_rss_item(cls, rss_item: RSSItem, added: bool = False, reason: str = "") -> 'NZBItem':
        """Create NZBItem from RSSItem."""
        return cls(
            title=rss_item.title,
            guid=rss_item.guid,
            link=rss_item.link,
            comments=rss_item.comments,
            pub_date=rss_item.pub_date,
            category=rss_item.category,
            description=rss_item.description,
            enclosure={
                'url': rss_item.enclosure.url,
                'length': rss_item.enclosure.length,
                'type': rss_item.enclosure.type
            },
            size=rss_item.size,
            files=rss_item.files,
            grabs=rss_item.grabs,
            password=rss_item.password,
            added_to_nzbget=added,
            reason=reason,
            processed_at=datetime.now().isoformat()
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'title': self.title,
            'guid': self.guid,
            'link': self.link,
            'comments': self.comments,
            'pubDate': self.pub_date,
            'category': self.category,
            'description': self.description,
            'enclosure': self.enclosure,
            'size': self.size,
            'files': self.files,
            'grabs': self.grabs,
            'password': self.password,
            'added_to_nzbget': self.added_to_nzbget,
            'reason': self.reason,
            'processed_at': self.processed_at
        }


@dataclass
class SonarrEpisode:
    """Sonarr episode information."""
    id: int
    series_id: int
    season_number: int
    episode_number: int
    title: str
    air_date: str
    monitored: bool
    has_file: bool

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SonarrEpisode':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            series_id=data['seriesId'],
            season_number=data['seasonNumber'],
            episode_number=data['episodeNumber'],
            title=data['title'],
            air_date=data.get('airDate', ''),
            monitored=data['monitored'],
            has_file=data['hasFile']
        )


@dataclass
class EpisodeMatch:
    """Episode matching result from AI."""
    season_number: Optional[int]
    episode_number: Optional[int]
    matched: bool = False

    @property
    def is_valid(self) -> bool:
        """Check if match is valid."""
        return self.matched and self.season_number is not None and self.episode_number is not None