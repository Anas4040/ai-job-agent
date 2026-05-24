from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_session
from app.models.application import Application, ApplicationStatus
from app.models.job import Job, JobAnalysis
from app.models.user import User

router = APIRouter()


@router.get("/stats")
async def dashboard_stats(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> dict[str, float | int]:
    total_jobs = await session.scalar(select(func.count(Job.id))) or 0
    total_applications = await session.scalar(
        select(func.count(Application.id)).where(Application.user_id == current_user.id)
    ) or 0
    applied = await session.scalar(
        select(func.count(Application.id)).where(
            Application.user_id == current_user.id,
            Application.status == ApplicationStatus.APPLIED.value,
        )
    ) or 0
    interviews = await session.scalar(
        select(func.count(Application.id)).where(
            Application.user_id == current_user.id,
            Application.status == ApplicationStatus.INTERVIEW.value,
        )
    ) or 0
    avg_match = await session.scalar(
        select(func.avg(JobAnalysis.skill_match_percentage)).where(JobAnalysis.user_id == current_user.id)
    ) or 0
    response_rate = (interviews / applied * 100) if applied else 0
    return {
        "total_jobs_found": total_jobs,
        "applications_sent": applied,
        "response_rate": round(response_rate, 2),
        "average_match_percentage": round(float(avg_match), 2),
        "interview_count": interviews,
        "tracked_applications": total_applications,
    }
