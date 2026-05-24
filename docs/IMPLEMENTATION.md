# Implementation Guide

## Step 1: Configure Environment

Create `.env` from `.env.example`, then set:

- `DATABASE_URL`
- `SECRET_KEY`
- `OPENAI_API_KEY`
- `BACKEND_CORS_ORIGINS`

## Step 2: Run the Stack

```bash
docker compose up --build
```

FastAPI creates tables on startup for the scaffold. For production, replace this with Alembic migrations.

## Step 3: Create a User Profile

Use `PATCH /api/v1/users/me/profile` to store:

- Skills
- Experience
- Projects
- Base resume
- Location

AI matching and document generation use this profile as the candidate source of truth.

## Step 4: Search Jobs

Call `POST /api/v1/jobs/search`. The `company` adapter returns demo data so the pipeline works immediately. LinkedIn, Indeed, and Rozee adapters are placeholders because those sites require platform-specific legal, rate-limit, auth, and anti-bot handling.

Recommended adapter progression:

1. Prefer official APIs or RSS feeds where available.
2. Add company career page adapters for target companies.
3. Store `external_id` whenever the source provides one.
4. Keep `source + dedupe_key` unique to avoid duplicates.

## Step 5: Analyze Jobs

Call `POST /api/v1/jobs/{job_id}/analyze`. With `OPENAI_API_KEY`, the system uses OpenAI JSON output. Without it, it falls back to a keyword-overlap estimate so local development still works.

## Step 6: Tailor Documents

Call `POST /api/v1/jobs/{job_id}/tailor`. The resume service generates:

- Matching skill highlights
- Reordered project emphasis
- ATS keywords
- Tailored summary
- Cover letter

The scaffold stores generated documents as markdown/text in PostgreSQL. In production, render markdown to PDF and store files in object storage.

## Step 7: Track Applications

Create an application with `POST /api/v1/applications`, then update status as the pipeline moves.

Statuses:

- Saved
- Applied
- Interview
- Rejected
- Offer

## Step 8: Automate Application Submission

The Playwright service currently:

- Opens the application link
- Fills common name, email, and phone fields when selectors match
- Leaves final submission disabled by design

For production, create per-site adapters with:

- Explicit selectors
- Upload field handling
- CAPTCHA and auth detection
- Human approval checkpoints
- Audit logging

## Step 9: Schedule Daily Work

The scheduler is configured for 09:00 Asia/Karachi. The scaffold logs the daily trigger. In production, run the scheduler as a separate worker and load each user's saved search preferences.

## Step 10: Deploy

Recommended production layout:

- API container behind HTTPS
- Separate scheduler worker
- Managed PostgreSQL
- Object storage for generated PDFs
- Secrets manager for API keys
- Centralized logs
- Queue system for long-running scrape, AI, and Playwright jobs

