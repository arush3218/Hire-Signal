from __future__ import annotations

import logging
import os
from typing import Any, Iterable

import requests

from backend.scrapers.base import BaseScraper, ScrapedJob

logger = logging.getLogger(__name__)


class AdzunaScraper(BaseScraper):
    def __init__(self) -> None:
        super().__init__(source_name="adzuna", min_delay=1.0, max_delay=3.0)
        self.app_id = os.getenv("ADZUNA_APP_ID")
        self.app_key = os.getenv("ADZUNA_APP_KEY")
        self.country = os.getenv("ADZUNA_COUNTRY", "in")
        self.base_url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/"

    def scrape(self, role: str, location: str, results_per_page: int = 20) -> list[ScrapedJob]:
        if not self.app_id or not self.app_key:
            logger.debug("Adzuna credentials missing; skipping Adzuna API")
            return []

        params = {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "what": role,
            "where": location,
            "results_per_page": results_per_page,
            "content-type": "application/json",
        }
        try:
            self._sleep()
            resp = requests.get(self.base_url + "1", params=params, headers=self._headers(), timeout=self.timeout)
            resp.raise_for_status()
            payload = resp.json()
        except Exception:
            logger.exception("Adzuna API request failed for %s / %s", role, location)
            return []

        records: Iterable[dict[str, Any]] = payload.get("results", []) if isinstance(payload, dict) else []
        jobs: list[ScrapedJob] = []
        for rec in records:
            title = str(rec.get("title") or "").strip()
            company = str((rec.get("company") or {}).get("display_name") or "").strip()
            job_location = str((rec.get("location") or {}).get("display_name") or location).strip()
            description = str(rec.get("description") or "").strip()
            if not title or not company:
                continue
            salary_min = rec.get("salary_min")
            salary_max = rec.get("salary_max")
            currency = rec.get("salary_currency")
            jobs.append(
                ScrapedJob(
                    title=title,
                    company=company,
                    location=job_location,
                    description=description,
                    source="adzuna",
                    salary_min=salary_min,
                    salary_max=salary_max,
                    salary_currency=currency,
                    url=str(rec.get("redirect_url") or rec.get("url") or "") or None,
                )
            )
        return jobs
