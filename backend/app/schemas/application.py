from datetime import datetime

from pydantic import BaseModel


class ApplicationCreate(BaseModel):
    job_id: int
    tailored_document_id: int | None = None
    notes: str | None = None


class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: str | None = None


class ApplicationOut(BaseModel):
    id: int
    job_id: int
    status: str
    notes: str | None
    submitted_at: datetime | None

    class Config:
        from_attributes = True

