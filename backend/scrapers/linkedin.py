from __future__ import annotations

import logging
import os
from collections.abc import Iterable
from typing import Any

import requests

from backend.scrapers.base import BaseScraper, ScrapedJob

logger = logging.getLogger(__name__)


class LinkedInScraper(BaseScraper):
    def __init__(self) -> None:
        super().__init__(source_name="linkedin", min_delay=3.0, max_delay=7.0)
        # Prefer free Jobspy API if configured; fall back to RapidAPI if available
        self.jobspy_key = os.getenv("JOBSPY_API_KEY")
        self.jobspy_url = os.getenv("JOBSPY_API_URL", "https://api.jobspy.example/v1/search")

        self.api_key = os.getenv("RAPIDAPI_KEY")
        self.api_host = os.getenv("RAPIDAPI_HOST", "linkedin-jobs-search.p.rapidapi.com")
        self.api_url = os.getenv("LINKEDIN_API_URL", "https://linkedin-jobs-search.p.rapidapi.com/search")

    def scrape(self, role: str, location: str) -> list[ScrapedJob]:
        # Prefer Adzuna (single free API) if configured
        try:
            from backend.scrapers.adzuna import AdzunaScraper

            adz = AdzunaScraper()
            jobs = adz.scrape(role, location)
            if jobs:
                return jobs
        except Exception:
            logger.debug("Adzuna unavailable or failed; falling back to configured providers")

        # Then try Jobspy (free) if configured
        jobs = self._scrape_jobspy(role, location)
        if jobs:
            return jobs

        # Then try RapidAPI-backed LinkedIn provider if configured
        jobs = self._scrape_api(role, location)
        if jobs:
            return jobs

        # Finally, fallback to HTML parsing
        return self._scrape_html(role, location)

    def _scrape_jobspy(self, role: str, location: str) -> list[ScrapedJob]:
        if not self.jobspy_key:
            logger.debug("Skipping Jobspy because JOBSPY_API_KEY is missing")
            return []

        headers = {**self._headers(), "Authorization": f"Bearer {self.jobspy_key}"}
        params = {"q": role, "location": location}
        try:
            self._sleep()
            resp = requests.get(self.jobspy_url, headers=headers, params=params, timeout=self.timeout)
            resp.raise_for_status()
            payload = resp.json()
        except Exception:
            logger.exception("Jobspy API scrape failed for %s / %s", role, location)
            return []

        records = []
        if isinstance(payload, list):
            records = payload
        elif isinstance(payload, dict):
            # Common shapes: {"results": [...]}, {"data": [...]}, or direct mapping
            records = payload.get("results") or payload.get("data") or payload.get("jobs") or []

        jobs: list[ScrapedJob] = []
        for record in records:
            title = str(record.get("title") or record.get("jobTitle") or record.get("position") or "").strip()
            company = str(record.get("company") or record.get("companyName") or "").strip()
            job_location = str(record.get("location") or location).strip()
            description = str(record.get("description") or record.get("snippet") or "").strip()
            if not title or not company:
                continue
            jobs.append(
                ScrapedJob(
                    title=title,
                    company=company,
                    location=job_location,
                    description=description,
                    source="jobspy",
                    url=str(record.get("url") or record.get("applyUrl") or "") or None,
                )
            )
        return jobs

    def _scrape_api(self, role: str, location: str) -> list[ScrapedJob]:
        if not self.api_key:
            logger.warning("Skipping LinkedIn API scrape because RAPIDAPI_KEY is missing")
            return []

        headers = {
            **self._headers(),
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host,
        }
        params = {"keywords": role, "location": location}
        try:
            self._sleep()
            response = requests.get(self.api_url, headers=headers, params=params, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except Exception:
            logger.exception("LinkedIn API scrape failed for %s / %s", role, location)
            return []

        records: Iterable[dict[str, Any]]
        if isinstance(payload, list):
            records = payload
        else:
            records = payload.get("jobs", []) if isinstance(payload, dict) else []

        jobs: list[ScrapedJob] = []
        for record in records:
            title = str(record.get("title") or record.get("jobTitle") or "").strip()
            company = str(record.get("company") or record.get("companyName") or "").strip()
            job_location = str(record.get("location") or location).strip()
            description = str(record.get("description") or record.get("jobDescription") or "").strip()
            if not title or not company:
                continue
            jobs.append(
                ScrapedJob(
                    title=title,
                    company=company,
                    location=job_location,
                    description=description,
                    source="linkedin",
                    url=str(record.get("url") or record.get("jobUrl") or "") or None,
                )
            )
        return jobs

    def _scrape_html(self, role: str, location: str) -> list[ScrapedJob]:
        soup = self._soup(
            "https://www.linkedin.com/jobs/search/",
            params={"keywords": role, "location": location},
        )
        if soup is None:
            return []

        jobs: list[ScrapedJob] = []
        for card in soup.select(".base-card, .base-search-card"):
            title_el = card.select_one(".base-search-card__title")
            company_el = card.select_one(".base-search-card__subtitle")
            location_el = card.select_one(".job-search-card__location")
            if not title_el or not company_el:
                continue
            jobs.append(
                ScrapedJob(
                    title=title_el.get_text(strip=True),
                    company=company_el.get_text(strip=True),
                    location=(location_el.get_text(strip=True) if location_el else location),
                    description="",
                    source="linkedin",
                    url=card.get("href"),
                )
            )
        return jobs
