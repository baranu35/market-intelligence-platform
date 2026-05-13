"""
Base Scraper
=============
Abstract base class for all platform scrapers.
Provides retry logic, rate limiting, and common parsing utilities.
"""

import requests
import time
import random
import logging
from abc import ABC, abstractmethod
from bs4 import BeautifulSoup
from typing import Optional

from ..models import Product, Review

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for competitor scrapers."""

    PLATFORM_NAME = "Generic"

    def __init__(self, delay_min: float = 1.5, delay_max: float = 3.5,
                 max_retries: int = 3, timeout: int = 30):
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "identity",
            "Connection": "keep-alive",
        })
        self.stats = {"requests": 0, "errors": 0, "retries": 0}

    def _fetch(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch URL with retry and exponential backoff."""
        self.stats["requests"] += 1
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                return BeautifulSoup(response.text, "html.parser")
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response else "?"
                logger.warning(f"HTTP {status} on {url} (attempt {attempt})")
                if status == 404:
                    return None
                if status == 429:
                    time.sleep(2 ** attempt * 5)
            except Exception as e:
                logger.warning(f"Fetch error: {e}")

            if attempt < self.max_retries:
                wait = 2 ** attempt + random.uniform(0, 1)
                self.stats["retries"] += 1
                time.sleep(wait)

        self.stats["errors"] += 1
        return None

    def _polite_delay(self):
        time.sleep(random.uniform(self.delay_min, self.delay_max))

    @abstractmethod
    def search(self, query: str, limit: int = 50) -> list[Product]:
        """Search for products and return Product objects."""
        ...

    @abstractmethod
    def get_product_details(self, url: str) -> Optional[Product]:
        """Fetch detailed info for a single product."""
        ...

    @abstractmethod
    def get_reviews(self, product_url: str, limit: int = 50) -> list[Review]:
        """Fetch reviews for a product."""
        ...
