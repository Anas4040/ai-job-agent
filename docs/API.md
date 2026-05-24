# API Documentation

Interactive OpenAPI documentation is available at `/docs` when the FastAPI service is running.

## Authentication

All protected routes require:

```http
Authorization: Bearer <access_token>
```

### Signup

`POST /api/v1/auth/signup`

```json
{
  "email": "user@example.com",
  "full_name": "User Name",
  "password": "password123"
}
```

### Login

`POST /api/v1/auth/login`

```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

## Users

`GET /api/v1/users/me`

Returns authenticated user and profile.

`PATCH /api/v1/users/me/profile`

Updates candidate skills, experience, projects, and base resume.

## Jobs

`POST /api/v1/jobs/search`

Searches configured job sources and stores deduplicated jobs.

```json
{
  "keywords": ["Python Developer", "Backend Developer"],
  "locations": ["Remote", "Pakistan"],
  "sources": ["company", "linkedin", "indeed", "rozee"]
}
```

`GET /api/v1/jobs`

Lists recent jobs.

`POST /api/v1/jobs/{job_id}/analyze`

Creates AI analysis with:

- Skill match percentage
- Missing skills
- Experience relevance
- ATS score
- Interview preparation questions

`POST /api/v1/jobs/{job_id}/tailor`

Creates:

- Tailored summary
- Resume markdown
- ATS keywords
- Custom cover letter

## Applications

`POST /api/v1/applications`

Creates a tracked application with `Saved` status.

`PATCH /api/v1/applications/{application_id}/status`

Updates one of:

- `Saved`
- `Applied`
- `Interview`
- `Rejected`
- `Offer`

`POST /api/v1/applications/{application_id}/submit`

Runs the Playwright application workflow. The default implementation opens the page and fills common fields, but intentionally does not click final submit until a site-specific adapter is reviewed.

## Dashboard

`GET /api/v1/dashboard/stats`

Returns totals for jobs, sent applications, response rate, average match, interviews, and tracked applications.

