from dataclasses import dataclass
from datetime import date
from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job
from app.schemas.job import JobSearchRequest


@dataclass
class ScrapedJob:
    source: str
    title: str
    company_name: str
    location: str | None
    salary: str | None
    description: str
    skills_required: str | None
    apply_link: str
    date_posted: date | None = None
    external_id: str | None = None


class BaseJobAdapter:
    source = "base"

    async def search(self, keyword: str, location: str) -> list[ScrapedJob]:
        raise NotImplementedError


class DemoCompanyAdapter(BaseJobAdapter):
    source = "company"

    async def search(self, keyword: str, location: str) -> list[ScrapedJob]:
        return [
            ScrapedJob(
                source=self.source,
                title=keyword,
                company_name="Example SaaS",
                location=location,
                salary=None,
                description=(
                    "Build async APIs with Python, FastAPI, PostgreSQL, SQLAlchemy, Docker, "
                    "CI/CD, and cloud deployment. Collaborate with frontend teams."
                ),
                skills_required="Python, FastAPI, PostgreSQL, SQLAlchemy, Docker, REST APIs",
                apply_link=f"https://careers.example.com/jobs/{keyword.lower().replace(' ', '-')}",
                date_posted=date.today(),
            )
        ]


class PlaceholderAdapter(BaseJobAdapter):
    def __init__(self, source: str) -> None:
        self.source = source

    async def search(self, keyword: str, location: str) -> list[ScrapedJob]:
        return []


class JobSearchService:
    def __init__(self) -> None:
        self.adapters: dict[str, BaseJobAdapter] = {
            "company": DemoCompanyAdapter(),
            "linkedin": PlaceholderAdapter("linkedin"),
            "indeed": PlaceholderAdapter("indeed"),
            "rozee": PlaceholderAdapter("rozee"),
        }

    async def search_and_store(self, session: AsyncSession, request: JobSearchRequest) -> list[Job]:
        stored: list[Job] = []
        for source in request.sources:
            adapter = self.adapters.get(source)
            if adapter is None:
                continue
            for keyword in request.keywords:
                for location in request.locations:
                    for scraped in await adapter.search(keyword, location):
                        job = await self._upsert_job(session, scraped)
                        stored.append(job)
        await session.commit()
        return stored

    async def _upsert_job(self, session: AsyncSession, scraped: ScrapedJob) -> Job:
        dedupe_key = self._dedupe_key(scraped)
        existing = await session.scalar(select(Job).where(Job.source == scraped.source, Job.dedupe_key == dedupe_key))
        if existing:
            return existing
        job = Job(dedupe_key=dedupe_key, **scraped.__dict__)
        session.add(job)
        await session.flush()
        return job

    def _dedupe_key(self, job: ScrapedJob) -> str:
        raw = job.external_id or job.apply_link or f"{job.title}:{job.company_name}:{job.location}"
        return sha256(raw.encode("utf-8")).hexdigest()


job_search_service = JobSearchService()

