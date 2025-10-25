#!/usr/bin/env python3

import json
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

class ChannelParser:
    """Parses channel listings from HTML into structured JSON-like objects."""

    def __init__(self, html: str):
        """Initialize with raw HTML."""
        self.soup = BeautifulSoup(html, 'html.parser')

    def _extract_url_from_onclick(self, onclick: str) -> str:
        """
        Extracts a URL from an inline onclick JavaScript call.
        Handles both window.open() and openEmbed() cases.
        """
        match = re.search(r"'(https?://[^']+)'", onclick)
        return match.group(1) if match else None

    def _parse_row(self, row) -> dict:
        """
        Parses a single <div class='row'> block and extracts structured data.
        """
        date = row.find("span", class_="ch-date")
        category = row.find("span", class_="ch-category")
        name = row.find("span", class_="ch-name")
        links = row.find_all("a", class_="hd-link")

        # Base structure
        data = {
            "name": name.text.strip() if name else None,
            "category": category.text.strip() if category else None,
            "channel_id": None,
            "watch_url": None,
            "embed_url": None,
            "date": date.text.strip() if date else None
        }

        # Parse links
        for link in links:
            onclick = link.get("onclick", "")
            channel_id = re.search(r"channel=(\d+)", onclick)
            if channel_id:
                data["channel_id"] = channel_id.group(1)

            url = self._extract_url_from_onclick(onclick)
            if "window.open" in onclick:
                data["watch_url"] = url
            elif "openEmbed" in onclick:
                data["embed_url"] = url

        return data

    def parse_channels(self) -> list:
        """
        Parses all <div class='row'> entries and returns a list of dicts.
        """
        rows = self.soup.find_all("div", class_="row")
        return [self._parse_row(row) for row in rows if row.find("span", class_="ch-name")]

    def to_json(self, indent: int = 4) -> str:
        """
        Converts parsed data into formatted JSON.
        """
        return json.dumps(self.parse_channels(), indent=indent)

# generic logger class to print to console 
class Logger:
    types = {
        "info": "[*]",
        "done": "[+]",
        "error": "[!]",
        "debug": "[#]",
    }

    @staticmethod
    def info(message):
        prefix = Logger.types.get("info", '')
        print(f"{prefix} {message}")

    @staticmethod
    def error(message):
        prefix = Logger.types.get("error", '')
        print(f"{prefix} {message}")

class SharkScraper():
    def __init__(self):
        self.name = "SharkStreams"
        self.icon = "https://sharkstreams.net/favicon.ico"
        self.url = "https://sharkstreams.net/"
        self.events = []
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
        }
        self.api_url = "https://sharkstreams.net/get-stream.php?channel="

    def _category_url(self, channel_name: str | None) -> str:
        if not channel_name:
            return self.url
        slug = channel_name.strip().lower().replace(" ", "-")
        return urljoin(self.url, f"category/{slug}")

    def get_events(self, channel_name=None):
        try:
            target_url = self._category_url(channel_name)
            response = requests.get(target_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            parser = ChannelParser(response.text)
            channels = parser.parse_channels()
            self.events = channels
            return channels
        except requests.RequestException as e:
            Logger.error(f"Error fetching channel data: {e}")
            self.events = []
            return []

    def _is_stream_accessible(self, url: str):
        """
        Perform a lightweight availability check so we can skip streams that respond with
        access violations such as HTTP 403/503.
        """
        try:
            # Some hosts reject HEAD, so fall back to GET if needed.
            response = requests.head(
                url,
                headers=self.headers,
                timeout=10,
                allow_redirects=True,
            )
            if response.status_code in (405, 501):
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=10,
                    allow_redirects=True,
                )
            return response.status_code < 400, response.status_code
        except requests.RequestException as exc:
            Logger.error(f"Failed to check stream {url}: {exc}")
            return False, None

    def get_stream(self, identifier):
        if not self.events:
            self.get_events()

        if not self.events:
            Logger.error("No event data available.")
            return []

        target_ids = set()
        if isinstance(identifier, int):
            target_ids.add(str(identifier))
        else:
            ident_str = str(identifier).strip()
            if ident_str.isdigit():
                target_ids.add(ident_str)
            else:
                query = ident_str.lower()
                for event in self.events:
                    channel_id = event.get("channel_id")
                    if not channel_id:
                        continue
                    name = (event.get("name") or "").lower()
                    category = (event.get("category") or "").lower()
                    if query in name or query in category:
                        target_ids.add(channel_id)

        target_ids = {cid for cid in target_ids if cid}
        if not target_ids:
            Logger.error(f"No channels found for identifier: {identifier}")
            return []

        streams = []
        inaccessible = []
        for channel_id in sorted(target_ids):
            try:
                response = requests.get(
                    f"{self.api_url}{channel_id}",
                    headers=self.headers,
                    timeout=10,
                )
                response.raise_for_status()
                data = response.json()
            except (requests.RequestException, ValueError) as exc:
                Logger.error(f"Failed to fetch stream for channel {channel_id}: {exc}")
                continue

            for url in data.get("urls", []):
                if not url or url in streams:
                    continue

                accessible, status_code = self._is_stream_accessible(url)
                if accessible:
                    streams.append(url)
                else:
                    inaccessible.append((url, status_code))

        for url, status in inaccessible:
            Logger.error(f"Stream blocked or unavailable ({status}): {url}")

        return streams

def main():
    logger = Logger()
    logger.info('Scraper is starting...')
    scraper = SharkScraper()
    
    logger.info(f"{scraper.name} initialized.")
    events = scraper.get_events()
    if events:
        logger.info(f"Found {len(events)} events:")
        for event in events:
            logger.info(f"\t{event['category']} - {event['name']} - {event['date']} - {event['embed_url']} - {event['channel_id']}")
    else:
        logger.error("No events found.")
        return

    # Prompt user to select event by channel id or channel name
    user_input = input("Enter channel id or part of channel/category name to select an event: ").strip()
    if not user_input:
        logger.error("No input provided.")
        return

    selected_events = []
    if user_input.isdigit():
        selected_events = [event for event in events if event.get('channel_id') == user_input]
    else:
        query = user_input.lower()
        if query.startswith("all"):
            selected_events = events
        else:
            selected_events = [
                event for event in events
                if query in (event.get('name') or '').lower()
                or query in (event.get('category') or '').lower()
            ]

    if selected_events:
        logger.info(f"Selected {len(selected_events)} event(s):")
        for event in selected_events:
            channel_id = event.get('channel_id')
            if not channel_id:
                logger.error(f"No channel id for event: {event.get('name')}")
                continue
            streams = scraper.get_stream(channel_id)
            if streams:
                logger.info(f"\t{event['category']} - {event['name']} - {event['date']} - channel {channel_id}")
                for stream in streams:
                    logger.info(f"\t\tStream URL: {stream}")
            else:
                logger.error(f"\tNo streams found for channel {event.get('category', '')} - {event.get('name', '')} - {channel_id}")
    else:
        logger.error("No matching events found.")
    
if __name__ == "__main__":
    main()
