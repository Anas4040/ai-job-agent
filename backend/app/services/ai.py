import json
from typing import Any

from openai import AsyncOpenAI

from app.core.config import settings
from app.models.job import Job
from app.models.user import UserProfile


class AIService:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    async def analyze_job(self, job: Job, profile: UserProfile | None) -> dict[str, Any]:
        if not self.client:
            return self._fallback_analysis(job, profile)
        prompt = {
            "job": {
                "title": job.title,
                "company": job.company_name,
                "description": job.description,
                "skills_required": job.skills_required,
            },
            "candidate": {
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
                        "Return JSON with skill_match_percentage, ats_score, missing_skills, "
                        "experience_relevance, interview_questions. Be practical and concise."
                    ),
                },
                {"role": "user", "content": json.dumps(prompt)},
            ],
        )
        content = response.choices[0].message.content or "{}"
        return self._normalize_analysis(json.loads(content))

    def _fallback_analysis(self, job: Job, profile: UserProfile | None) -> dict[str, Any]:
        candidate_skills = set((getattr(profile, "skills", "") or "").lower().replace(",", " ").split())
        job_words = set(((job.skills_required or "") + " " + job.description).lower().replace(",", " ").split())
        overlap = candidate_skills.intersection(job_words)
        match = min(95, round((len(overlap) / max(len(job_words), 1)) * 500, 2))
        missing = sorted(list(job_words.difference(candidate_skills)))[:12]
        return {
            "skill_match_percentage": match,
            "ats_score": match,
            "missing_skills": ", ".join(missing),
            "experience_relevance": "Fallback estimate based on keyword overlap. Configure OPENAI_API_KEY for deeper analysis.",
            "interview_questions": "Describe a FastAPI project.; How do you optimize SQL queries?; Explain async Python.",
        }

    def _normalize_analysis(self, data: dict[str, Any]) -> dict[str, Any]:
        return {
            "skill_match_percentage": float(data.get("skill_match_percentage", 0)),
            "ats_score": float(data.get("ats_score", 0)),
            "missing_skills": self._stringify(data.get("missing_skills", "")),
            "experience_relevance": self._stringify(data.get("experience_relevance", "")),
            "interview_questions": self._stringify(data.get("interview_questions", "")),
        }

    def _stringify(self, value: Any) -> str:
        if isinstance(value, list):
            return "; ".join(str(item) for item in value)
        return str(value)


ai_service = AIService()

