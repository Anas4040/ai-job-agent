# AI Job Application Automation System

Full-stack scaffold for an AI-assisted job search, resume tailoring, cover letter generation, application tracking, and dashboard system.

## Stack

- FastAPI, SQLAlchemy 2, PostgreSQL
- Playwright for browser automation
- OpenAI API for matching, ATS scoring, resumes, cover letters, and interview prep
- React, Vite, Tailwind CSS
- Docker and Docker Compose

## Quick Start

1. Copy environment variables:

```bash
cp .env.example .env
```

2. Add your `OPENAI_API_KEY` and adjust database credentials if needed.

3. Start services:

```bash
docker compose up --build
```

4. Open:

- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Frontend: http://localhost:5173

## Important Notes

Automated applications can violate job board terms or trigger anti-bot systems. This scaffold keeps platform-specific scraping and submission logic isolated in adapters. Review each target platform's terms, prefer official APIs or company career pages, and use human approval before submitting applications.

## Project Structure

```text
backend/
  app/
    api/              REST route modules
    core/             config, security, logging
    db/               engine/session/base
    models/           SQLAlchemy models
    schemas/          Pydantic schemas
    services/         AI, scraping, resume, Playwright, scheduler
frontend/
  src/
    components/       UI components
    pages/            Dashboard, auth, jobs
    services/         API client
docker-compose.yml
```

## Main API Routes

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `GET /api/v1/users/me`
- `POST /api/v1/jobs/search`
- `GET /api/v1/jobs`
- `GET /api/v1/jobs/{job_id}`
- `POST /api/v1/jobs/{job_id}/analyze`
- `POST /api/v1/jobs/{job_id}/tailor`
- `POST /api/v1/applications`
- `PATCH /api/v1/applications/{application_id}/status`
- `POST /api/v1/applications/{application_id}/submit`
- `GET /api/v1/dashboard/stats`

## Database Schema

- `users`: auth and profile data
- `user_profiles`: resume source, skills, experience, preferences
- `jobs`: scraped jobs with unique `source + external_id/apply_link`
- `job_analyses`: AI match, missing skills, ATS score, interview prep
- `tailored_documents`: generated resume and cover letter content
- `applications`: status pipeline and submission history

## Local Development

Backend:

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Deployment

For production:

1. Use managed PostgreSQL.
2. Set `SECRET_KEY`, `OPENAI_API_KEY`, and CORS origins.
3. Run the API behind HTTPS.
4. Run scheduler workers separately from API replicas.
5. Persist generated documents in S3-compatible object storage.
6. Add platform-specific application adapters only after legal and terms review.

