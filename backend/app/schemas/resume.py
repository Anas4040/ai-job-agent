from pydantic import BaseModel


class TailoredDocumentOut(BaseModel):
    id: int
    job_id: int
    tailored_summary: str
    resume_markdown: str
    cover_letter: str
    ats_keywords: str

    class Config:
        from_attributes = True

