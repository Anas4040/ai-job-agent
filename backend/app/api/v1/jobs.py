from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_session
from app.models.job import Job, JobAnalysis
from app.models.resume import TailoredDocument
from app.models.user import User
from app.schemas.job import JobAnalysisOut, JobOut, JobSearchRequest
from app.schemas.resume import TailoredDocumentOut
from app.services.ai import ai_service
from app.services.resume import resume_service
from app.services.scrapers import job_search_service

router = APIRouter()


@router.post("/search", response_model=list[JobOut])
async def search_jobs(
    payload: JobSearchRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Job]:
    del current_user
    jobs = await job_search_service.search_and_store(session, payload)
    return jobs


@router.get("", response_model=list[JobOut])
async def list_jobs(session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)) -> list[Job]:
    del current_user
    result = await session.scalars(select(Job).order_by(Job.created_at.desc()).limit(100))
    return list(result)


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)) -> Job:
    del current_user
    job = await session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/analyze", response_model=JobAnalysisOut)
async def analyze_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> JobAnalysis:
    job = await session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    analysis_data = await ai_service.analyze_job(job, current_user.profile)
    analysis = JobAnalysis(job_id=job.id, user_id=current_user.id, **analysis_data)
    session.add(analysis)
    await session.commit()
    await session.refresh(analysis)
    return analysis


@router.post("/{job_id}/tailor", response_model=TailoredDocumentOut)
async def tailor_documents(
    job_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> TailoredDocument:
    job = await session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    docs = await resume_service.create_tailored_documents(job, current_user.profile)
    tailored = TailoredDocument(job_id=job.id, user_id=current_user.id, **docs)
    session.add(tailored)
    await session.commit()
    await session.refresh(tailored)
    return tailored

