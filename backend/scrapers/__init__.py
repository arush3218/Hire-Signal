from backend.scrapers.adzuna import AdzunaScraper
from backend.scrapers.indeed import IndeedScraper
from backend.scrapers.glassdoor import GlassdoorScraper
from backend.scrapers.linkedin import LinkedInScraper

import logging
from backend.database import SessionLocal
from backend.models import JobPosting
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger(__name__)

import datetime

def _get_week_start(dt: datetime.datetime) -> datetime.date:
    return (dt - datetime.timedelta(days=dt.weekday())).date()

def run_all_scrapers():
    """Runs all scrapers against a set of predefined roles and saves the results."""
    from backend.parsers import parse_seniority, parse_remote_type
    roles = ['Software Engineer', 'Data Analyst', 'Product Manager']
    locations = ['remote', 'New York', 'London']

    scrapers = [AdzunaScraper(), IndeedScraper(), GlassdoorScraper(), LinkedInScraper()]

    session = SessionLocal()
    try:
        for role in roles:
            for location in locations:
                for scraper in scrapers:
                    try:
                        results = scraper.scrape(role, location)
                        logger.info("Scraper %s yielded %d jobs for %s in %s", type(scraper).__name__, len(results), role, location)
                        
                        added = 0
                        now = datetime.datetime.utcnow()
                        week_start = _get_week_start(now)
                        for job in results:
                            new_posting = JobPosting(
                                title=job.title or "",
                                company=job.company or "",
                                location=job.location or "",
                                description=job.description or "",
                                source=type(scraper).__name__,
                                role_category=role,
                                scraped_at=now,
                                week_start=week_start,
                                seniority=parse_seniority(job.title or ""),
                                remote_type=parse_remote_type(job.location or ""),
                                salary_min=None,
                                salary_max=None,
                                salary_currency=None
                            )
                            session.add(new_posting)
                            try:
                                session.commit()
                                added += 1
                            except IntegrityError:
                                session.rollback() # Skip duplicate
                        logger.info("Added %d new jobs from %s", added, type(scraper).__name__)
                    except Exception as e:
                        logger.error("Scraper %s failed for %s, %s: %s", type(scraper).__name__, role, location, str(e))
    finally:
        session.close()
