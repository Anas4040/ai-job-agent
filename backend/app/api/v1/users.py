from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_session
from app.models.user import User, UserProfile
from app.schemas.user import ProfileUpdate, UserOut

router = APIRouter()


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me/profile", response_model=UserOut)
async def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> User:
    if current_user.profile is None:
        current_user.profile = UserProfile()
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user.profile, field, value)
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user, attribute_names=["profile"])
    return current_user
