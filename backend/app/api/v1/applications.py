from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_session
from app.models.application import Application, ApplicationStatus
from app.models.job import Job
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationOut, ApplicationStatusUpdate
from app.services.applicator import application_bot

router = APIRouter()


@router.post("", response_model=ApplicationOut)
async def create_application(
    payload: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Application:
    job = await session.get(Job, payload.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    application = Application(user_id=current_user.id, **payload.model_dump())
    session.add(application)
    await session.commit()
    await session.refresh(application)
    return application


@router.get("", response_model=list[ApplicationOut])
async def list_applications(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Application]:
    result = await session.scalars(select(Application).where(Application.user_id == current_user.id))
    return list(result)


@router.patch("/{application_id}/status", response_model=ApplicationOut)
async def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Application:
    application = await session.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    application.status = payload.status
    application.notes = payload.notes
    await session.commit()
    await session.refresh(application)
    return application


@router.post("/{application_id}/submit", response_model=ApplicationOut)
async def submit_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Application:
    application = await session.get(Application, application_id)
    if not application or application.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    await application_bot.submit(session, application)
    application.status = ApplicationStatus.APPLIED.value
    application.submitted_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(application)
    return application

