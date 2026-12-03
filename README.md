# Relay — take over and assistant

This is my takeover of the Relay ticket tracker. I fixed the security issues first (`TRIAGE.md`), refactored the backend to Controller-Service-Repository, and built the ticket assistant in the existing app.

## Run it

Backend (Python 3.12 or newer):

    cd relay/backend
    python -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"
    uvicorn app.main:app --reload

Frontend (Node 20 or newer):

    cd relay/frontend
    npm install
    npm run dev

The database is a SQLite file, created and seeded on first start. Delete `relay/backend/relay.db` to reset it. Sign in at `http://localhost:5173` (seed users are in `relay/README.md`).

## Tests

    cd relay/backend
    pytest

All tests use `ScriptedLLM`, so they do not need an API key. Frontend check is `npm run build` in `relay/frontend`.

## Model

The assistant uses `OpenAICompatibleClient` (`gpt-4o-mini` by default). Copy `relay/backend/.env.example` to `.env` and set `LLM_API_KEY` to try it for real. Without a key, tests still pass with the scripted model.
