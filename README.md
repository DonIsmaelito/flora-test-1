# Antibiotic Stewardship Assistant (Test App)

A minimal healthcare AI agent to test containerization and pipeline performance. It serves a simple chat UI and a FastAPI backend that drafts outpatient antibiotic suggestions for common scenarios (e.g., UTI without red flags, strep pharyngitis), for demonstration purposes only. Not for clinical use.

## Features

- Simple chat UI (single page, same origin)
- Backend: FastAPI with `/health`, `/version`, `/api/chat`
- LLM integration with OpenAI (or mock if no key)
- No database required
- Containerization is handled by Flora (no Dockerfile in this repo)

## Quickstart (dev)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-... # optional, otherwise responses are mocked
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

Open http://localhost:8080

## Environment

- OPENAI_API_KEY (optional)
- OPENAI_MODEL (default: gpt-4o-mini)
- APP_VERSION (default: 0.1.0)

## Deployment

Flora will containerize this app for you. Provide the GitHub repo URL and a short description; Flora builds, runs health checks, tests with fake patient data, and hosts the agent if all checks pass.

## API

- GET /health -> {"status":"ok"}
- GET /version -> {"version":"0.1.0"}
- POST /api/chat -> {messages: [{role, content}], response: "..."}
  - Accepts user messages; returns assistant reply
  - Uses OpenAI if configured; otherwise returns deterministic guidance
