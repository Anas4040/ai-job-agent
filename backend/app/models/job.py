from datetime import date, datetime
from enum import Enum

from sqlalchemy import Date, DateTime, Float, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class JobSource(str, Enum):
    LINKEDIN = "linkedin"
    INDEED = "indeed"
    ROZEE = "rozee"
    COMPANY = "company"


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("source", "dedupe_key", name="uq_jobs_source_dedupe_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50), index=True)
    external_id: Mapped[str | None] = mapped_column(String(255))
    dedupe_key: Mapped[str] = mapped_column(String(500), index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    company_name: Mapped[str] = mapped_column(String(255), index=True)
    location: Mapped[str | None] = mapped_column(String(255))
    salary: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    skills_required: Mapped[str | None] = mapped_column(Text)
    apply_link: Mapped[str] = mapped_column(Text)
    date_posted: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    analyses = relationship("JobAnalysis", back_populates="job", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="job")


class JobAnalysis(Base):
    __tablename__ = "job_analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    skill_match_percentage: Mapped[float] = mapped_column(Float)
    ats_score: Mapped[float] = mapped_column(Float)
    missing_skills: Mapped[str] = mapped_column(Text)
    experience_relevance: Mapped[str] = mapped_column(Text)
    interview_questions: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    job = relationship("Job", back_populates="analyses")

