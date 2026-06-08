from __future__ import annotations

import re
from typing import List

from backend.scrapers.base import ScrapedJob

# Fixed master skills list (do not modify at runtime)
MASTER_SKILLS: List[str] = [
    # Languages
    "Python", "SQL", "R", "JavaScript", "TypeScript", "Go", "Rust", "Scala",
    # Data & Analytics
    "Pandas", "NumPy", "dbt", "Spark", "Airflow", "Kafka", "Flink",
    "Tableau", "Power BI", "Looker", "Metabase", "Redash",
    "BigQuery", "Snowflake", "Redshift", "Databricks", "duckdb",
    # Cloud & Infra
    "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform",
    "Lambda", "S3", "EC2",
    # ML & AI
    "TensorFlow", "PyTorch", "scikit-learn", "Hugging Face", "LangChain",
    "OpenAI", "MLflow", "Ray",
    # Orchestration & Automation
    "Airflow", "Prefect", "n8n", "Zapier", "dbt", "Great Expectations",
    # Product & Design
    "Figma", "Sketch", "Notion", "Jira", "Confluence", "Mixpanel",
    "Amplitude", "Segment", "PostHog",
    # Other Engineering
    "FastAPI", "Django", "Flask", "React", "Next.js", "PostgreSQL",
    "MongoDB", "Redis", "GraphQL", "REST API", "Git",
]

# Precompute lowercase forms for efficient matching
_LOWER_SKILLS = [s.lower() for s in MASTER_SKILLS]


def _word_boundary_regex(token: str) -> re.Pattern[str]:
    # Build regex that matches the token as a whole word (case-insensitive)
    safe = re.escape(token)
    return re.compile(rf"\b{safe}\b", flags=re.IGNORECASE)


# For short tokens like 'R' or 'Go' we prefer word-boundary matching to avoid false positives
_SHORT_SKILLS = {s for s in MASTER_SKILLS if len(s) <= 2}
_WORD_REGEXES = {s: _word_boundary_regex(s) for s in _SHORT_SKILLS}


def extract_skills(text: str) -> List[str]:
    """Return a list of skills found in `text` by case-insensitive substring matching.

    Rules:
    - For short skills (length <= 2) use word-boundary regex to avoid false positives.
    - For others, use case-insensitive substring "in" matching.
    - Results are returned in the order of `MASTER_SKILLS` with duplicates removed.
    """
    if not text:
        return []
    text_lower = text.lower()

    found: List[str] = []
    seen: set[str] = set()
    for orig, low in zip(MASTER_SKILLS, _LOWER_SKILLS):
        if orig in seen:
            continue
        hit = False
        if orig in _SHORT_SKILLS:
            # use regex
            if _WORD_REGEXES[orig].search(text):
                hit = True
        else:
            if low in text_lower:
                hit = True

        if hit:
            found.append(orig)
            seen.add(orig)
    return found


def extract_from_job(job: ScrapedJob) -> List[str]:
    """Extract skills from a `ScrapedJob` by scanning title + description."""
    parts = [job.title or "", job.description or ""]
    combined = "\n".join(parts)
    return extract_skills(combined)


def extract_new_skills() -> None:
    """Read recent un-processed job postings and extract skill mentions."""
    import logging
    from backend.database import SessionLocal
    from backend.models import JobPosting, SkillMention
    from sqlalchemy import select
    import datetime

    logger = logging.getLogger(__name__)
    session = SessionLocal()
    try:
        stmt = select(JobPosting).order_by(JobPosting.scraped_at.desc()).limit(200)
        jobs = session.scalars(stmt).all()

        added = 0
        for job in jobs:
            text = (job.title or "") + "\n" + (job.description or "")
            found = extract_skills(text)
            for skill in found:
                sm = SkillMention(
                    job_id=job.id,
                    skill=skill,
                    week_start=job.week_start
                )
                session.add(sm)
                try:
                    session.commit()
                    added += 1
                except Exception:
                    session.rollback() # Skip duplicate skill mentions
        
        logger.info("Extracted %d new skill mentions.", added)
    finally:
        session.close()


if __name__ == "__main__":
    sample = "Experience with Python, SQL, dbt, and Go. Familiar with React and Docker."
    print(extract_skills(sample))
