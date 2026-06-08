from __future__ import annotations

import uuid

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class JobPosting(Base):
    __tablename__ = "job_postings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    company: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(Text, nullable=False)
    seniority: Mapped[str] = mapped_column(String(32), nullable=False)
    remote_type: Mapped[str] = mapped_column(String(32), nullable=False)
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_currency: Mapped[str | None] = mapped_column(String(16), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    role_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    scraped_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    week_start: Mapped[object] = mapped_column(Date, nullable=False, index=True)

    skill_mentions: Mapped[list[SkillMention]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
    )


class SkillMention(Base):
    __tablename__ = "skill_mentions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("job_postings.id", ondelete="CASCADE"), nullable=False, index=True)
    skill: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    week_start: Mapped[object] = mapped_column(Date, nullable=False, index=True)

    job: Mapped[JobPosting] = relationship(back_populates="skill_mentions")


class WeeklyAggregate(Base):
    __tablename__ = "weekly_aggregates"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    week_start: Mapped[object] = mapped_column(Date, nullable=False, index=True)
    role_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    skill: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    posting_count: Mapped[int] = mapped_column(Integer, nullable=False)
    avg_salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_salary_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    remote_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    entry_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    mid_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    senior_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
