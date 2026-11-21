# Demo Guide

## Start

1. Configure backend environment values from `backend/.env.example`; provide a strong JWT secret and SMTP/Gemini/database settings as needed.
2. Start the backend from `backend`: `python -m uvicorn app.main:app --reload`.
3. Start the frontend from `frontend`: `npm run dev`.
4. Register a unique account and sign in.
5. Add a repository metadata association, then use the repair workspace and select a ZIP or TAR.GZ source archive.
6. Inspect the persisted run in Repair History and its report/logs where available.

## This environment

Supabase DNS resolution failed during the audit; the backend selected its existing SQLite fallback. Docker CLI/daemon was unavailable, so do not interpret a repair workflow status as proof of real Docker verification. GitHub OAuth is not configured, so no remote source fetch, push, or pull request occurs. Do not use production credentials or a sensitive archive in a local demo.

## Validation

Backend: `cd backend; .\venv\Scripts\python.exe -m pytest tests -q`
Frontend: `cd frontend; npm run build` and `npm run lint`

See [TEST_RESULTS.md](TEST_RESULTS.md) for the last verification evidence and limits.
