#!/usr/bin/env python3

"""
Base scraper interface for all stream scrapers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class BaseScraper(ABC):
    """Abstract base class for all stream scrapers."""

    def __init__(self):
        """Initialize base scraper attributes."""
        self.name: str = ""
        self.icon: str = ""
        self.url: str = ""
        self.events: List[Dict] = []

    @abstractmethod
    def get_events(self, channel_name: Optional[str] = None) -> List[Dict]:
        """
        Fetch available events/channels.

        Args:
            channel_name: Optional channel or category name to filter by.

        Returns:
            List of event dictionaries with channel information.
        """
        pass

    @abstractmethod
    def get_stream(self, identifier) -> List[str]:
        """
        Get stream URLs for a given identifier.

        Args:
            identifier: Channel ID, name, or search query.

        Returns:
            List of accessible stream URLs.
        """
        pass

    def get_name(self) -> str:
        """Get the scraper name."""
        return self.name

    def get_url(self) -> str:
        """Get the scraper base URL."""
        return self.url

    def get_icon(self) -> str:
        """Get the scraper icon URL."""
        return self.icon
