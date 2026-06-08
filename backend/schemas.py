from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class WeeklyAggregateOut(BaseModel):
    week_start: date
    role_category: str
    skill: Optional[str]
    posting_count: int
    avg_salary_min: Optional[float]
    avg_salary_max: Optional[float]
    remote_pct: Optional[float]
    entry_pct: Optional[float]
    mid_pct: Optional[float]
    senior_pct: Optional[float]


class OverviewRole(BaseModel):
    role: str
    postings: int


class OverviewResponse(BaseModel):
    total_postings: int
    wow_delta_pct: Optional[float]
    fastest_growing_role: Optional[dict]
    most_demanded_skill: Optional[dict]
    remote_pct: Optional[float]
    top_roles: List[OverviewRole]


class HeatmapCell(BaseModel):
    skill: str
    week_start: date
    count: int


class HeatmapResponse(BaseModel):
    weeks: List[date]
    skills: List[str]
    matrix: List[List[int]]  # rows = skills, cols = weeks


class RoleStatPoint(BaseModel):
    week_start: date
    count: int


class SalaryPoint(BaseModel):
    week_start: date
    avg_min: Optional[float]
    avg_max: Optional[float]


class RoleProfileResponse(BaseModel):
    postings_this_week: int
    avg_salary_min: Optional[float]
    avg_salary_max: Optional[float]
    remote_pct: Optional[float]
    entry_pct: Optional[float]
    posting_trend: List[RoleStatPoint]
    salary_trend: List[SalaryPoint]
    seniority_breakdown: dict
    remote_breakdown: dict
    top_skills: List[dict]
    top_companies: List[dict]


class SkillCompareResponse(BaseModel):
    skill_a: str
    skill_b: str
    weekly_counts: List[dict]
    avg_salary_per_skill: dict
    top_roles_per_skill: dict


class EmergingSignal(BaseModel):
    skill: str
    growth_pct: float
    roles: List[str]
    example_companies: List[str]
    sparkline: List[int]


class EmergingResponse(BaseModel):
    emerging: List[EmergingSignal]


class MetaRolesResponse(BaseModel):
    roles: List[str]


class MetaSkillsResponse(BaseModel):
    skills: List[str]


class MetaLastUpdatedResponse(BaseModel):
    last_updated: Optional[datetime]
