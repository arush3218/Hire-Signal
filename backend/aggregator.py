from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import JobPosting, SkillMention, WeeklyAggregate


def _monday_for(d: date) -> date:
    # Return the Monday of the week containing date d
    return d - timedelta(days=d.weekday())


def _compute_role_aggregates(session: Session, week_start: date) -> List[WeeklyAggregate]:
    # Get distinct role categories for the week
    roles = (
        session.query(JobPosting.role_category)
        .filter(JobPosting.week_start == week_start)
        .distinct()
        .all()
    )
    aggregates: List[WeeklyAggregate] = []
    for (role,) in roles:
        jobs_q = session.query(JobPosting).filter(JobPosting.week_start == week_start, JobPosting.role_category == role)
        total = jobs_q.count()
        if total == 0:
            continue
        avg_min = float(jobs_q.with_entities(func.avg(JobPosting.salary_min)).scalar() or 0) or None
        avg_max = float(jobs_q.with_entities(func.avg(JobPosting.salary_max)).scalar() or 0) or None

        remote_count = jobs_q.filter(JobPosting.remote_type == "remote").count()
        remote_pct = (remote_count / total) * 100.0

        entry_count = jobs_q.filter(JobPosting.seniority == "entry").count()
        mid_count = jobs_q.filter(JobPosting.seniority == "mid").count()
        senior_count = jobs_q.filter((JobPosting.seniority == "senior") | (JobPosting.seniority == "lead")).count()

        wa = WeeklyAggregate(
            week_start=week_start,
            role_category=role,
            skill=None,
            posting_count=total,
            avg_salary_min=avg_min,
            avg_salary_max=avg_max,
            remote_pct=remote_pct,
            entry_pct=(entry_count / total) * 100.0,
            mid_pct=(mid_count / total) * 100.0,
            senior_pct=(senior_count / total) * 100.0,
        )
        aggregates.append(wa)
    return aggregates


def _compute_skill_aggregates(session: Session, week_start: date) -> List[WeeklyAggregate]:
    # Find all (role, skill) pairs for the week via join
    pairs = (
        session.query(JobPosting.role_category, SkillMention.skill)
        .join(SkillMention, SkillMention.job_id == JobPosting.id)
        .filter(SkillMention.week_start == week_start, JobPosting.week_start == week_start)
        .distinct()
        .all()
    )
    aggregates: List[WeeklyAggregate] = []
    for role, skill in pairs:
        # get distinct job ids for this role+skill
        job_ids = [r[0] for r in (
            session.query(JobPosting.id)
            .join(SkillMention, SkillMention.job_id == JobPosting.id)
            .filter(
                SkillMention.week_start == week_start,
                JobPosting.week_start == week_start,
                JobPosting.role_category == role,
                SkillMention.skill == skill,
            )
            .distinct()
            .all()
        )]
        total = len(job_ids)
        if total == 0:
            continue
        # aggregates from JobPosting for these ids
        avg_min = float(session.query(func.avg(JobPosting.salary_min)).filter(JobPosting.id.in_(job_ids)).scalar() or 0) or None
        avg_max = float(session.query(func.avg(JobPosting.salary_max)).filter(JobPosting.id.in_(job_ids)).scalar() or 0) or None
        remote_count = session.query(func.count()).filter(JobPosting.id.in_(job_ids), JobPosting.remote_type == "remote").scalar() or 0
        entry_count = session.query(func.count()).filter(JobPosting.id.in_(job_ids), JobPosting.seniority == "entry").scalar() or 0
        mid_count = session.query(func.count()).filter(JobPosting.id.in_(job_ids), JobPosting.seniority == "mid").scalar() or 0
        senior_count = session.query(func.count()).filter(JobPosting.id.in_(job_ids), (JobPosting.seniority == "senior") | (JobPosting.seniority == "lead")).scalar() or 0

        wa = WeeklyAggregate(
            week_start=week_start,
            role_category=role,
            skill=skill,
            posting_count=total,
            avg_salary_min=avg_min,
            avg_salary_max=avg_max,
            remote_pct=(remote_count / total) * 100.0,
            entry_pct=(entry_count / total) * 100.0,
            mid_pct=(mid_count / total) * 100.0,
            senior_pct=(senior_count / total) * 100.0,
        )
        aggregates.append(wa)
    return aggregates


def recompute_aggregates(session: Session, week_start: Optional[date] = None) -> Dict[str, int]:
    """Recompute weekly aggregates for `week_start` (Monday).

    Deletes existing `weekly_aggregates` rows for the week and writes new aggregates.
    Returns a summary dict with counts of created aggregates.
    """
    if week_start is None:
        week_start = _monday_for(date.today())

    # normalize week_start to Monday
    week_start = _monday_for(week_start)

    # Remove existing aggregates for the week
    session.query(WeeklyAggregate).filter(WeeklyAggregate.week_start == week_start).delete()
    session.flush()

    role_aggs = _compute_role_aggregates(session, week_start)
    skill_aggs = _compute_skill_aggregates(session, week_start)

    for ag in role_aggs + skill_aggs:
        session.add(ag)

    session.commit()

    return {"roles": len(role_aggs), "skills": len(skill_aggs), "total": len(role_aggs) + len(skill_aggs)}
