"""
Scrapers package for stream scraping functionality.
"""

from .base import BaseScraper
from .sharkscraper import SharkScraper, ChannelParser

__all__ = ['BaseScraper', 'SharkScraper', 'ChannelParser']
