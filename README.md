# StreamScraper

A modular, extensible Python application for scraping stream URLs from various streaming websites. Built with a clean architecture that makes it easy to add support for new streaming sites.

## Features

- **Multi-site support**: Modular architecture for multiple streaming sites
- **Command-line interface**: Full CLI with argparse for automation and scripting
- **Extensible design**: Easy to add new scrapers with abstract base class
- **Stream validation**: Checks stream accessibility before returning URLs
- **Flexible querying**: Search by channel ID, name, category, or get all streams
- **Type-safe**: Full type hints for better IDE support and code clarity

## Installation

### Requirements

- Python 3.8+
- Required packages:

```bash
pip install requests beautifulsoup4
```

### Quick Setup

```bash
git clone <repository-url>
cd streamscraper
pip install -r requirements.txt  # If requirements.txt exists
```

## Usage

### Basic Commands

#### List Available Scrapers

```bash
python scraper.py --list-scrapers
```

#### List All Events

```bash
python scraper.py --scraper shark --list
```

### Searching and Filtering

#### Search by Event Name

```bash
# Search for UFC events
python scraper.py --scraper shark --query "UFC"

# Search for NBA games
python scraper.py --scraper shark --query "NBA"
```

#### Search by Channel ID

```bash
python scraper.py --scraper shark --query "12345"
```

#### Filter by Category

```bash
python scraper.py --scraper shark --category "sports" --list
```

### Getting Stream URLs

#### Get Streams for Specific Query

```bash
python scraper.py --scraper shark --stream "UFC"
```

#### Get All Available Streams

```bash
python scraper.py --scraper shark --stream "all"
```

### Command-Line Options

```
--scraper, -s        Scraper to use (e.g., shark, sharkstreams)
--list-scrapers      List all available scrapers
--list, -l           List all available events
--query, -q          Search query (channel id, name, or "all")
--category, -c       Filter by category/channel name
--stream             Get stream URLs for a specific query
```

## Project Structure

```
streamscraper/
├── scraper.py              # Main application entry point
├── scrapers/               # Scraper implementations
│   ├── __init__.py        # Package initialization
│   ├── base.py            # Abstract base scraper class
│   └── sharkscraper.py    # SharkStreams scraper
└── utils/                  # Utility modules
    ├── __init__.py        # Package initialization
    └── logger.py          # Logging utility
```

## Architecture

### Base Scraper

All scrapers inherit from `BaseScraper` abstract class which defines the interface:

```python
class BaseScraper(ABC):
    @abstractmethod
    def get_events(self, channel_name: Optional[str] = None) -> List[Dict]:
        """Fetch available events/channels."""
        pass

    @abstractmethod
    def get_stream(self, identifier) -> List[str]:
        """Get stream URLs for a given identifier."""
        pass
```

### Adding a New Scraper

1. **Create a new scraper file** in `scrapers/` directory:

```python
# scrapers/newscraper.py
from typing import List, Dict, Optional
from .base import BaseScraper

class NewScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.name = "New Streaming Site"
        self.url = "https://example.com"
        self.icon = "https://example.com/favicon.ico"

    def get_events(self, channel_name: Optional[str] = None) -> List[Dict]:
        # Implement event fetching logic
        pass

    def get_stream(self, identifier) -> List[str]:
        # Implement stream URL fetching logic
        pass
```

2. **Register the scraper** in `scraper.py`:

```python
from scrapers.newscraper import NewScraper

SCRAPERS = {
    'shark': SharkScraper,
    'sharkstreams': SharkScraper,
    'new': NewScraper,  # Add your scraper here
}
```

3. **Use your new scraper**:

```bash
python scraper.py --scraper new --list
```

## Examples

### Example 1: Find and Watch a Specific Event

```bash
# List all events
python scraper.py --scraper shark --list

# Search for a specific event
python scraper.py --scraper shark --query "Premier League"

# Get stream URLs
python scraper.py --scraper shark --stream "Premier League"
```

### Example 2: Filter by Category

```bash
# Filter events by MMA category
python scraper.py --scraper shark --category "mma" --list

# Get streams for UFC in MMA category
python scraper.py --scraper shark --category "mma" --stream "UFC"
```

### Example 3: Scripting and Automation

```bash
#!/bin/bash
# Save all UFC stream URLs to a file
python scraper.py --scraper shark --stream "UFC" > ufc_streams.txt
```

## Development

### Code Style

- Follow PEP 8 guidelines
- Use type hints for all function signatures
- Add docstrings to all classes and methods
- Keep methods small and focused

### Testing

To test your scraper implementation:

```bash
# Test listing events
python scraper.py --scraper shark --list

# Test searching
python scraper.py --scraper shark --query "test"

# Test stream fetching
python scraper.py --scraper shark --stream "test"
```

## Logging

The application uses a custom Logger class with different log levels:

- `[*]` Info messages
- `[!]` Error messages
- `[+]` Success messages (available but not currently used)
- `[#]` Debug messages (available but not currently used)

## Troubleshooting

### No events found

- Check your internet connection
- Verify the scraper site is accessible
- Try a different category filter

### Stream URLs not working

- Some streams may be geo-restricted
- Stream availability changes frequently
- Try fetching streams again as the list updates

### Import errors

Make sure you're running from the project root directory:

```bash
cd /path/to/streamscraper
python scraper.py --list-scrapers
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests if applicable
5. Submit a pull request

## Disclaimer

This tool is for educational purposes only. Users are responsible for complying with the terms of service of the websites they scrape and ensuring they have the right to access any content.

## License

[Add your license here]

## Support

For issues, questions, or contributions, please open an issue on the repository.
