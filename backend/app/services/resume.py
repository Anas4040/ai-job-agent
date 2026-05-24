import json
from typing import Any

from openai import AsyncOpenAI

from app.core.config import settings
from app.models.job import Job
from app.models.user import UserProfile


class ResumeService:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    async def create_tailored_documents(self, job: Job, profile: UserProfile | None) -> dict[str, str]:
        if not self.client:
            return self._fallback_documents(job, profile)
        payload = {
            "job": {
                "title": job.title,
                "company": job.company_name,
                "description": job.description,
                "skills_required": job.skills_required,
            },
            "candidate": {
                "base_resume": getattr(profile, "base_resume", None),
                "skills": getattr(profile, "skills", None),
                "experience": getattr(profile, "experience", None),
                "projects": getattr(profile, "projects", None),
            },
        }
        response = await self.client.chat.completions.create(
            model=settings.openai_model,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Generate JSON with tailored_summary, resume_markdown, cover_letter, ats_keywords. "
                        "Highlight matching skills, reorder projects by relevance, and keep claims truthful."
                    ),
                },
                {"role": "user", "content": json.dumps(payload)},
            ],
        )
        data: dict[str, Any] = json.loads(response.choices[0].message.content or "{}")
        return {
            "tailored_summary": str(data.get("tailored_summary", "")),
            "resume_markdown": str(data.get("resume_markdown", "")),
            "cover_letter": str(data.get("cover_letter", "")),
            "ats_keywords": self._stringify(data.get("ats_keywords", "")),
        }

    def _fallback_documents(self, job: Job, profile: UserProfile | None) -> dict[str, str]:
        skills = getattr(profile, "skills", "") or "Python, FastAPI, SQLAlchemy, PostgreSQL"
        summary = f"Backend developer focused on {job.title} requirements with strengths in {skills}."
        resume = f"# Tailored Resume\n\n## Summary\n{summary}\n\n## Skills\n{skills}\n\n## Relevant Experience\n{getattr(profile, 'experience', '') or 'Add experience in your profile.'}\n\n## Projects\n{getattr(profile, 'projects', '') or 'Add projects in your profile.'}"
        cover = f"Dear {job.company_name} Hiring Team,\n\nI am excited to apply for the {job.title} role. My background aligns with your needs in {skills}.\n\nSincerely,\nYour Name"
        return {
            "tailored_summary": summary,
            "resume_markdown": resume,
            "cover_letter": cover,
            "ats_keywords": job.skills_required or skills,
        }

    def _stringify(self, value: Any) -> str:
        if isinstance(value, list):
            return ", ".join(str(item) for item in value)
        return str(value)


resume_service = ResumeService()

