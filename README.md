# Talent Intelligence

An AI-assisted recruiting and workforce planning workspace. Search employees, candidates, and alumni together, compare people with open roles, and review why a profile matched.

This repository contains a working prototype built with Next.js, FastAPI, PostgreSQL, Redis/arq, and optional Qdrant vector search. OpenRouter provides the chat and resume extraction models.

## What you can try

- Search employees, candidates, and alumni with skill, location, experience, notice-period, and availability filters.
- Review internal capacity and allocations, including bench and rolling-off status.
- Add job descriptions, compare roles with internal or external talent, and inspect skill gaps.
- Ingest resumes as text or files, then review parsed profiles and duplicate suggestions.
- Ask the copilot questions about the talent pool and create shortlists.

The seeded records are synthetic. Search and ranking help a recruiter review profiles; they do not make hiring decisions.

## Run locally

Requirements: Docker Compose and an OpenRouter API key. The key is only used by the backend; keep it in `.env` and out of Git.

```bash
cp .env.example .env
# Set OPENROUTER_API_KEY in .env
docker compose up --build
```

In another terminal, seed the demo users and synthetic records:

```bash
make seed
```

- Web app: http://localhost:3001
- API docs: http://localhost:8000/docs
- API health: http://localhost:8000/api/v1/health

Demo login after seeding: `recruiter@example.com` / `recruiter123`.

## Deploy on Render

The root `render.yaml` is a Render Blueprint for the API, Next.js web app, and PostgreSQL. In Render, [create a new Blueprint](https://render.com/docs/infrastructure-as-code) from this GitHub repository and provide `OPENROUTER_API_KEY` when prompted. The first API deploy runs the Alembic migrations and seeds synthetic demo data once.

The default Blueprint leaves Qdrant unset, so semantic vector search is disabled while structured search and the rest of the app remain available. To enable vector search, set `QDRANT_URL` and `QDRANT_API_KEY` on the API service. The Render API processes resume parsing inline so it can read uploaded files from its own filesystem; local Docker Compose keeps the separate Redis/arq worker setup. The frontend reads the API's public Render URL at build time, and the API allows the bearer-token browser requests used by this app.

The web app, API, and database use Render's free plans. Render's [free PostgreSQL databases expire after 30 days](https://render.com/docs/free). Uploaded files use the service filesystem and can disappear on redeploy or restart. Do not upload real candidate resumes to this demo deployment.

For a public demo, use an OpenRouter key with a spending limit. The seeded recruiter login is shared and can trigger AI-powered features.

## Local architecture

```mermaid
flowchart LR
    Browser[Next.js web app] -->|REST + bearer token| API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> Queue[(Redis queue)]
    Queue --> Worker[arq worker]
    Worker --> AI[OpenRouter]
    API --> AI
    API -. optional vectors .-> Qdrant[(Qdrant)]
    Worker -. optional vectors .-> Qdrant
```

## Repository map

- `frontend/` — Next.js app and production/development Dockerfiles
- `backend/app/` — FastAPI routes, models, and services
- `backend/alembic/` — database migrations
- `backend/scripts/` — demo seed data and production startup script
- `backend/tests/` — backend tests
- `render.yaml` — Render Blueprint
- `docker-compose.yml` — local development stack

## Useful commands

| Command | Purpose |
|---|---|
| `make up` | Start the local Compose stack |
| `make seed` | Add demo users and synthetic data |
| `make test` | Run backend tests |
| `make migrate` | Apply Alembic migrations |
| `make logs` | Follow API and frontend logs |

## Configuration

See `.env.example` for local settings. `OPENROUTER_API_KEY` is required for LLM-powered extraction and copilot requests. `QDRANT_URL` is optional; leave it blank to use structured search without vector retrieval. Never commit `.env` or real resume data.
