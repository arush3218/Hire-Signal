from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import JobPosting, WeeklyAggregate
from backend.schemas import (
    HeatmapResponse,
    MetaLastUpdatedResponse,
    MetaRolesResponse,
    MetaSkillsResponse,
    OverviewResponse,
    RoleProfileResponse,
    WeeklyAggregateOut,
)
from backend.skill_extractor import MASTER_SKILLS
from sqlalchemy import func

app = FastAPI(title="HireSignal")


def _monday_for(d: date) -> date:
    return d - timedelta(days=d.weekday())


@app.get("/api/meta/skills", response_model=MetaSkillsResponse)
def meta_skills() -> MetaSkillsResponse:
    return MetaSkillsResponse(skills=list(MASTER_SKILLS))


@app.get("/api/meta/roles", response_model=MetaRolesResponse)
def meta_roles(db: Session = Depends(get_db)) -> MetaRolesResponse:
    roles = db.query(JobPosting.role_category).distinct().all()
    roles_list = [r[0] for r in roles if r[0]]
    return MetaRolesResponse(roles=roles_list)


@app.get("/api/meta/last-updated", response_model=MetaLastUpdatedResponse)
def meta_last_updated(db: Session = Depends(get_db)) -> MetaLastUpdatedResponse:
    last = db.query(JobPosting.scraped_at).order_by(JobPosting.scraped_at.desc()).first()
    return MetaLastUpdatedResponse(last_updated=(last[0] if last else None))


@app.get("/api/overview", response_model=OverviewResponse)
def overview(db: Session = Depends(get_db)) -> OverviewResponse:
    week_start = _monday_for(date.today())
    # total postings this week (role-level aggregates)
    total = (
        db.query(WeeklyAggregate)
        .filter(WeeklyAggregate.week_start == week_start, WeeklyAggregate.skill == None)
        .with_entities(func_sum := None)
    )
    # Since ORM usage is verbose, fall back to raw aggregation
    role_aggs = (
        db.query(WeeklyAggregate)
        .filter(WeeklyAggregate.week_start == week_start, WeeklyAggregate.skill == None)
        .all()
    )
    total_postings = sum(r.posting_count for r in role_aggs)

    # WoW delta: compare to previous week
    prev_week = week_start - timedelta(weeks=1)
    prev_aggs = (
        db.query(WeeklyAggregate)
        .filter(WeeklyAggregate.week_start == prev_week, WeeklyAggregate.skill == None)
        .all()
    )
    prev_total = sum(r.posting_count for r in prev_aggs) if prev_aggs else 0
    wow_delta = None
    if prev_total:
        wow_delta = ((total_postings - prev_total) / prev_total) * 100.0

    # Fastest growing role: by percent growth week-over-week
    growth = []
    role_map_prev = {r.role_category: r.posting_count for r in prev_aggs}
    for r in role_aggs:
        prev = role_map_prev.get(r.role_category, 0)
        if prev == 0:
            pct = float('inf') if r.posting_count > 0 else 0.0
        else:
            pct = ((r.posting_count - prev) / prev) * 100.0
        growth.append((r.role_category, pct))
    fastest = None
    if growth:
        fastest = max(growth, key=lambda x: (x[1] if x[1] != float('inf') else -1))
        fastest = {"role": fastest[0], "growth_pct": fastest[1]}

    # Most demanded skill: top skill from weekly_aggregates (skill != None)
    skill_aggs = (
        db.query(WeeklyAggregate)
        .filter(WeeklyAggregate.week_start == week_start, WeeklyAggregate.skill != None)
        .all()
    )
    most_skill = None
    if skill_aggs:
        top_skill = max(skill_aggs, key=lambda s: s.posting_count)
        most_skill = {"skill": top_skill.skill, "count": top_skill.posting_count}

    # Remote % this week: compute across role-level aggregates
    remote_pct = None
    if role_aggs:
        # compute weighted average
        total_remote_weighted = sum((r.remote_pct or 0.0) * r.posting_count / 100.0 for r in role_aggs)
        remote_pct = (total_remote_weighted / total_postings) * 100.0 if total_postings else 0.0

    top_roles = [ {"role": r.role_category, "postings": r.posting_count} for r in sorted(role_aggs, key=lambda x: x.posting_count, reverse=True)[:8] ]

    top_roles_objs = [
        OverviewResponse.__fields__["top_roles"].type_.__fields__ if False else None
    ]

    # Build OverviewRole-like dicts
    top_roles_list = [ {"role": r.role_category, "postings": r.posting_count} for r in sorted(role_aggs, key=lambda x: x.posting_count, reverse=True)[:8] ]

    return OverviewResponse(
        total_postings=total_postings,
        wow_delta_pct=wow_delta,
        fastest_growing_role=fastest,
        most_demanded_skill=most_skill,
        remote_pct=remote_pct,
        top_roles=[ type('X', (), t)() for t in top_roles_list ],
    )
