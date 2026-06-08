from __future__ import annotations

import logging
import os
from typing import Iterable, Any

import requests
from bs4 import BeautifulSoup

from backend.scrapers.base import BaseScraper, ScrapedJob

logger = logging.getLogger(__name__)


class IndeedScraper(BaseScraper):
    def __init__(self) -> None:
        super().__init__(source_name="indeed", min_delay=2.0, max_delay=5.0)
        self.publisher_id = os.getenv("INDEED_PUBLISHER_ID")
        self.api_url = os.getenv("INDEED_API_URL", "http://api.indeed.com/ads/apisearch")

    def scrape(self, role: str, location: str) -> list[ScrapedJob]:
        # Prefer Adzuna if configured
        try:
            from backend.scrapers.adzuna import AdzunaScraper

            adz = AdzunaScraper()
            jobs = adz.scrape(role, location)
            if jobs:
                return jobs
        except Exception:
            pass

        jobs = self._scrape_api(role, location)
        if jobs:
            return jobs
        return self._scrape_html(role, location)

    def _scrape_api(self, role: str, location: str) -> list[ScrapedJob]:
        if not self.publisher_id:
            logger.warning("Skipping Indeed API scrape because INDEED_PUBLISHER_ID is missing")
            return []

        params = {
            "publisher": self.publisher_id,
            "q": role,
            "l": location,
            "format": "json",
            "v": "2",
            "limit": 25,
        }
        try:
            self._sleep()
            resp = requests.get(self.api_url, params=params, headers=self._headers(), timeout=self.timeout)
            resp.raise_for_status()
            payload = resp.json()
        except Exception:
            logger.exception("Indeed API scrape failed for %s / %s", role, location)
            return []

        records: Iterable[dict[str, Any]] = payload.get("results", []) if isinstance(payload, dict) else []
        jobs: list[ScrapedJob] = []
        for rec in records:
            title = str(rec.get("jobtitle") or rec.get("title") or "").strip()
            company = str(rec.get("company") or "").strip()
            job_location = str(rec.get("formattedLocation") or rec.get("location") or location).strip()
            description = str(rec.get("snippet") or "").strip()
            if not title or not company:
                continue
            salary = rec.get("salary")
            salary_min = salary_max = None
            salary_currency = None
            if salary:
                # best-effort parse if salary string present (leave None on failure)
                try:
                    # naive hook: extract numbers
                    import re

                    nums = re.findall(r"\d+(?:[\d,\.]+)?", str(salary))
                    if nums:
                        parsed = [float(n.replace(',', '')) for n in nums]
                        if len(parsed) == 1:
                            salary_min = salary_max = parsed[0]
                        elif len(parsed) >= 2:
                            salary_min, salary_max = parsed[0], parsed[1]
                except Exception:
                    salary_min = salary_max = None

            jobs.append(
                ScrapedJob(
                    title=title,
                    company=company,
                    location=job_location,
                    description=description,
                    source="indeed",
                    salary_min=salary_min,
                    salary_max=salary_max,
                    salary_currency=salary_currency,
                    url=str(rec.get("url") or rec.get("jobkey") or "") or None,
                )
            )
        return jobs

    def _scrape_html(self, role: str, location: str) -> list[ScrapedJob]:
        soup = self._soup("https://www.indeed.com/jobs", params={"q": role, "l": location})
        if soup is None:
            return []
        jobs: list[ScrapedJob] = []
        for card in soup.select(".jobsearch-SerpJobCard, .result"):
            title_el = card.select_one(".jobTitle, .jobtitle, .title")
            company_el = card.select_one(".company, .companyName")
            location_el = card.select_one(".location, .companyLocation")
            snippet_el = card.select_one(".summary, .job-snippet")
            if not title_el or not company_el:
                continue
            jobs.append(
                ScrapedJob(
                    title=title_el.get_text(strip=True),
                    company=company_el.get_text(strip=True),
                    location=(location_el.get_text(strip=True) if location_el else location),
                    description=(snippet_el.get_text(strip=True) if snippet_el else ""),
                    source="indeed",
                    url=(card.select_one('a') and card.select_one('a').get('href')),
                )
            )
        return jobs
