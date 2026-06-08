from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Optional

from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from backend.database import DATABASE_URL

logger = logging.getLogger(__name__)


def _safe_run_pipeline() -> None:
    """Run scraping -> skill extraction -> aggregation pipeline with safe error handling.

    This function attempts to call the following functions if they exist:
      - scrape_all_sources()
      - extract_skills()
      - recompute_aggregates()
      - log_run_summary()

    Each step is wrapped in try/except so scheduler continues even on failures.
    """
    try:
        from backend.scrapers import __all__ as _all_scrapers  # optional
    except Exception:
        _all_scrapers = None

    logger.info("Scheduler pipeline started at %s", datetime.utcnow().isoformat())

    # 1. scrape_all_sources
    try:
        from backend.scrapers import run_all_scrapers  # type: ignore

        logger.info("Running run_all_scrapers()")
        run_all_scrapers()
    except Exception:  # pragma: no cover - runtime glue
        logger.exception("run_all_scrapers() not available or failed")

    # 2. extract_skills
    try:
        from backend.skill_extractor import MASTER_SKILLS  # ensure available
        from backend import skill_extractor as _se  # type: ignore

        logger.info("Running skill extraction")
        if hasattr(_se, "extract_new_skills"):
            _se.extract_new_skills()
        else:
            logger.debug("No extract_new_skills() hook implemented; skipping")
    except Exception:
        logger.exception("Skill extraction failed or not configured")

    # 3. recompute_aggregates
    try:
        from backend.database import SessionLocal
        from backend.aggregator import recompute_aggregates

        s = SessionLocal()
        try:
            summary = recompute_aggregates(s)
            logger.info("recompute_aggregates result: %s", summary)
        finally:
            s.close()
    except Exception:
        logger.exception("recompute_aggregates failed")

    # 4. log_run_summary
    try:
        if hasattr(__import__("backend"), "log_run_summary"):
            backend = __import__("backend")
            backend.log_run_summary()
        else:
            logger.debug("No log_run_summary() hook implemented; skipping")
    except Exception:
        logger.exception("log_run_summary failed")

    logger.info("Scheduler pipeline finished at %s", datetime.utcnow().isoformat())


def start_scheduler(database_url: Optional[str] = None, job_id: str = "hiresignal_weekly") -> BackgroundScheduler:
    """Start the background scheduler with a persistent jobstore.

    Schedules a job that runs every Monday at 06:00 UTC to run the pipeline.
    Returns the `BackgroundScheduler` instance.
    """
    jobstore_url = database_url or os.getenv("DATABASE_URL") or DATABASE_URL

    jobstores = {
        "default": SQLAlchemyJobStore(url=jobstore_url),
    }

    scheduler = BackgroundScheduler(jobstores=jobstores)

    # Cron trigger: Monday at 06:00 UTC
    trigger = CronTrigger(day_of_week="mon", hour=6, minute=0, timezone="UTC")

    # Add job if not present
    try:
        scheduler.add_job(_safe_run_pipeline, trigger, id=job_id, replace_existing=True)
    except Exception:
        logger.exception("Failed to add scheduler job")

    scheduler.start()
    logger.info("Scheduler started with job id=%s", job_id)
    return scheduler


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    start_scheduler()
    # Keep running when executed directly
    import time

    try:
        while True:
            time.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        pass
