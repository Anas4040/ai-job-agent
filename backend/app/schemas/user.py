from pydantic import BaseModel, EmailStr


class UserProfileOut(BaseModel):
    headline: str | None = None
    location: str | None = None
    skills: str | None = None
    experience: str | None = None
    projects: str | None = None
    base_resume: str | None = None

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    profile: UserProfileOut | None = None

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    headline: str | None = None
    location: str | None = None
    skills: str | None = None
    experience: str | None = None
    projects: str | None = None
    base_resume: str | None = None

