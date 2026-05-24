from datetime import date

from pydantic import BaseModel, HttpUrl


class JobSearchRequest(BaseModel):
    keywords: list[str] = [
        "Python Developer",
        "Backend Developer",
        "FastAPI Developer",
        "Software Engineer Intern",
    ]
    locations: list[str] = ["Remote", "Pakistan"]
    sources: list[str] = ["linkedin", "indeed", "rozee", "company"]


class JobOut(BaseModel):
    id: int
    source: str
    title: str
    company_name: str
    location: str | None
    salary: str | None
    description: str
    skills_required: str | None
    apply_link: str
    date_posted: date | None

    class Config:
        from_attributes = True


class JobAnalysisOut(BaseModel):
    id: int
    job_id: int
    skill_match_percentage: float
    ats_score: float
    missing_skills: str
    experience_relevance: str
    interview_questions: str

    class Config:
        from_attributes = True

