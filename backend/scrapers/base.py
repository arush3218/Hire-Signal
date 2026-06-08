from __future__ import annotations

import logging
import random
import time
from dataclasses import dataclass
from typing import Any

import requests
from bs4 import BeautifulSoup

try:
    from fake_useragent import UserAgent
except ImportError:  # pragma: no cover - optional dependency fallback
    UserAgent = None

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ScrapedJob:
    title: str
    company: str
    location: str
    description: str
    source: str
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    url: str | None = None


class BaseScraper:
    source_name: str

    def __init__(self, source_name: str, min_delay: float, max_delay: float, timeout: float = 30.0) -> None:
        self.source_name = source_name
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.timeout = timeout
        self._user_agent = self._build_user_agent()

    def _build_user_agent(self) -> str:
        if UserAgent is None:
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

        try:
            return UserAgent().random
        except Exception:
            logger.warning("Failed to build rotating user agent for %s", self.source_name)
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

    def _headers(self) -> dict[str, str]:
        return {
            "User-Agent": self._user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _sleep(self) -> None:
        time.sleep(random.uniform(self.min_delay, self.max_delay))

    def _get(self, url: str, params: dict[str, Any] | None = None) -> requests.Response | None:
        try:
            self._sleep()
            response = requests.get(url, params=params, headers=self._headers(), timeout=self.timeout)
            response.raise_for_status()
            return response
        except requests.RequestException:
            logger.exception("Request failed for %s against %s", self.source_name, url)
            return None
        except Exception:
            logger.exception("Unexpected scraper failure for %s against %s", self.source_name, url)
            return None

    def _soup(self, url: str, params: dict[str, Any] | None = None) -> BeautifulSoup | None:
        response = self._get(url, params=params)
        if response is None:
            return None
        return BeautifulSoup(response.text, "html.parser")
