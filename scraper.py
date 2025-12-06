#!/usr/bin/env python3

"""
Main scraper application for streamscraper.
"""

import argparse
import sys
from typing import List, Dict, Optional

from scrapers.base import BaseScraper
from scrapers.sharkscraper import SharkScraper
from utils.logger import Logger


# Registry of available scrapers
SCRAPERS = {
    'shark': SharkScraper,
    'sharkstreams': SharkScraper,
}


class StreamScraperApp:
    """Main application class for stream scraping."""

    def __init__(self, scraper: BaseScraper):
        """
        Initialize the StreamScraperApp.

        Args:
            scraper: A scraper instance to use for fetching events and streams.
        """
        self.scraper = scraper
        self.logger = Logger()
        self.events: List[Dict] = []

    def fetch_events(self, category: Optional[str] = None) -> bool:
        """
        Fetch available events from the scraper.

        Args:
            category: Optional category/channel name to filter events.

        Returns:
            True if events were found, False otherwise.
        """
        self.logger.info(f"{self.scraper.name} initialized.")
        self.events = self.scraper.get_events(category)

        if self.events:
            self.logger.info(f"Found {len(self.events)} events:")
            return True
        else:
            self.logger.error("No events found.")
            return False

    def list_events(self) -> None:
        """Display all available events."""
        for event in self.events:
            category = event.get('category', 'N/A')
            name = event.get('name', 'N/A')
            date = event.get('date', 'N/A')
            embed_url = event.get('embed_url', 'N/A')
            channel_id = event.get('channel_id', 'N/A')
            self.logger.info(f"\t{category} - {name} - {date} - {embed_url} - {channel_id}")

    def filter_events(self, query: str) -> List[Dict]:
        """
        Filter events based on user query.

        Args:
            query: User input for filtering (channel id, name, category, or 'all').

        Returns:
            List of matching events.
        """
        if query.lower() == 'all':
            return self.events

        if query.isdigit():
            return [event for event in self.events if event.get('channel_id') == query]

        query_lower = query.lower()
        return [
            event for event in self.events
            if query_lower in (event.get('name') or '').lower()
            or query_lower in (event.get('category') or '').lower()
        ]

    def get_streams(self, query: str) -> List[str]:
        """
        Get stream URLs for a given query.

        Args:
            query: Channel ID, name, or search query.

        Returns:
            List of stream URLs.
        """
        if query.lower() == 'all':
            all_streams = []
            for event in self.events:
                channel_id = event.get('channel_id')
                if channel_id:
                    streams = self.scraper.get_stream(channel_id)
                    all_streams.extend(streams)
            return list(set(all_streams))  # Remove duplicates

        return self.scraper.get_stream(query)

    def display_streams(self, query: str) -> None:
        """
        Display streams for matching events.

        Args:
            query: Search query for filtering events.
        """
        selected_events = self.filter_events(query)

        if not selected_events:
            self.logger.error("No matching events found.")
            return

        self.logger.info(f"Selected {len(selected_events)} event(s):")
        for event in selected_events:
            channel_id = event.get('channel_id')
            if not channel_id:
                self.logger.error(f"No channel id for event: {event.get('name')}")
                continue

            streams = self.scraper.get_stream(channel_id)
            if streams:
                category = event.get('category', 'N/A')
                name = event.get('name', 'N/A')
                date = event.get('date', 'N/A')
                self.logger.info(f"\t{category} - {name} - {date} - channel {channel_id}")
                for stream in streams:
                    self.logger.info(f"\t\tStream URL: {stream}")
            else:
                category = event.get('category', '')
                name = event.get('name', '')
                self.logger.error(f"\tNo streams found for {category} - {name} - {channel_id}")


def get_scraper(scraper_name: str) -> Optional[BaseScraper]:
    """
    Get a scraper instance by name.

    Args:
        scraper_name: Name of the scraper to instantiate.

    Returns:
        Scraper instance or None if not found.
    """
    scraper_class = SCRAPERS.get(scraper_name.lower())
    if scraper_class:
        return scraper_class()
    return None


def list_scrapers() -> None:
    """List all available scrapers."""
    logger = Logger()
    logger.info("Available scrapers:")
    seen = set()
    for name, scraper_class in SCRAPERS.items():
        if scraper_class not in seen:
            instance = scraper_class()
            logger.info(f"  {name}: {instance.name} ({instance.url})")
            seen.add(scraper_class)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        description='Stream scraper - fetch stream URLs from various streaming sites',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --scraper shark --list
  %(prog)s --scraper shark --query "UFC"
  %(prog)s --scraper shark --query "12345" --category "sports"
  %(prog)s --scraper shark --stream "NBA"
  %(prog)s --list-scrapers
        """
    )

    parser.add_argument(
        '--scraper', '-s',
        type=str,
        help='Scraper to use (e.g., shark, sharkstreams)'
    )

    parser.add_argument(
        '--list-scrapers',
        action='store_true',
        help='List all available scrapers'
    )

    parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='List all available events'
    )

    parser.add_argument(
        '--query', '-q',
        type=str,
        help='Search query (channel id, name, or "all")'
    )

    parser.add_argument(
        '--category', '-c',
        type=str,
        help='Filter by category/channel name'
    )

    parser.add_argument(
        '--stream',
        type=str,
        help='Get stream URLs for a specific query'
    )

    return parser.parse_args()


def main():
    """Entry point for the scraper application."""
    args = parse_arguments()
    logger = Logger()

    # List available scrapers
    if args.list_scrapers:
        list_scrapers()
        return

    # Require scraper selection for other operations
    if not args.scraper:
        logger.error("Please specify a scraper with --scraper. Use --list-scrapers to see available options.")
        sys.exit(1)

    # Get scraper instance
    scraper = get_scraper(args.scraper)
    if not scraper:
        logger.error(f"Unknown scraper: {args.scraper}. Use --list-scrapers to see available options.")
        sys.exit(1)

    # Initialize app
    app = StreamScraperApp(scraper)

    # Fetch events
    if not app.fetch_events(args.category):
        sys.exit(1)

    # List events
    if args.list:
        app.list_events()
        return

    # Get streams for query
    if args.stream:
        app.display_streams(args.stream)
        return

    # Display events matching query
    if args.query:
        app.display_streams(args.query)
        return

    # Default: list all events
    logger.info("Use --list to see all events, or --stream/--query to search")
    app.list_events()


if __name__ == "__main__":
    main()
