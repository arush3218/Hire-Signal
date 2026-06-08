from __future__ import annotations

import logging
import random
import re
from typing import Any, Iterable

from bs4 import BeautifulSoup

from backend.scrapers.base import BaseScraper, ScrapedJob

logger = logging.getLogger(__name__)


class GlassdoorScraper(BaseScraper):
    """Glassdoor scraper — HTML-only with aggressive backoff and graceful failure.

    Glassdoor blocks aggressively; this scraper uses long randomized delays,
    rotating user agent (if available), and broad exception handling. It will
    return an empty list on failure rather than raising.
    """

    def __init__(self) -> None:
        super().__init__(source_name="glassdoor", min_delay=5.0, max_delay=8.0)
        # Glassdoor does not provide a public API in this design
        self.base_url = "https://www.glassdoor.com/Job/jobs.htm"

    def scrape(self, role: str, location: str) -> list[ScrapedJob]:
        return self._scrape_html(role, location)

    def _extract_salary(self, text: str) -> tuple[float | None, float | None, str | None]:
        if not text:
            return None, None, None
        try:
            nums = re.findall(r"\d+[\d,\.]*", text.replace('$', ''))
            parsed = [float(n.replace(',', '')) for n in nums]
            if len(parsed) == 0:
                return None, None, None
            if len(parsed) == 1:
                return parsed[0], parsed[0], "USD"
            return parsed[0], parsed[1], "USD"
        except Exception:
            return None, None, None

    def _scrape_html(self, role: str, location: str) -> list[ScrapedJob]:
        try:
            soup = self._soup(self.base_url, params={"sc.keyword": role, "locT": "C", "locId": ""})
            if soup is None:
                return []

            jobs: list[ScrapedJob] = []
            # Targets per product spec: .job-title, .employer-name, .salary-estimate, .location
            for card in soup.select(".react-job-listing, .jl, .jobListing, .job"):
                try:
                    title_el = card.select_one(".job-title, .jobTitle, .jobLink, .jobInfoItem .jobLink")
                    company_el = card.select_one(".employer-name, .company, .jobEmpolyerName, .jobInfoItem .jobEmpolyerName")
                    location_el = card.select_one(".location, .loc, .jobLocation")
                    salary_el = card.select_one(".salary-estimate, .salary, .salarySnippet")
                    if not title_el or not company_el:
                        continue

                    title = title_el.get_text(strip=True)
                    company = company_el.get_text(strip=True)
                    job_location = location_el.get_text(strip=True) if location_el else location
                    salary_text = salary_el.get_text(strip=True) if salary_el else ""
                    salary_min, salary_max, currency = self._extract_salary(salary_text)

                    # Try to fetch a description snippet if present
                    desc_el = card.select_one(".jobDescriptionContent, .job-snippet, .job-desc, .jobDescription")
                    description = desc_el.get_text(strip=True) if desc_el else ""

                    url_el = card.select_one("a")
                    url = None
                    if url_el:
                        href = url_el.get("href")
                        if href:
                            url = href if href.startswith("http") else f"https://www.glassdoor.com{href}"

                    jobs.append(
                        ScrapedJob(
                            title=title,
                            company=company,
                            location=job_location,
                            description=description,
                            source="glassdoor",
                            salary_min=salary_min,
                            salary_max=salary_max,
                            salary_currency=currency,
                            url=url,
                        )
                    )
                except Exception:
                    logger.exception("Failed to parse a Glassdoor job card; skipping")
                    continue

            # Deduplicate by title+company+location
            seen = set()
            unique_jobs: list[ScrapedJob] = []
            for j in jobs:
                key = (j.title.lower(), j.company.lower(), j.location.lower())
                if key in seen:
                    continue
                seen.add(key)
                unique_jobs.append(j)

            return unique_jobs
        except Exception:
            logger.exception("Glassdoor HTML scrape failed")
            return []
