# REAPER — Autonomous Software Repair Engine

CiPher's REAPER is an existing React/Vite and FastAPI application for authenticated repository metadata and repair workflow experiments. Its interface uses the Obsidian Emerald identity and the five-agent workflow. External GitHub actions are disabled; repair analysis requires a user-provided archive.

## Current implementation status

Authentication uses Argon2 password hashing, JWT access tokens, refresh sessions, and user-scoped repository/repair/report queries. The frontend is connected to the backend and displays persisted user records. Archive validation and patch application have unit coverage. A runnable Docker verification path is implemented but Docker is not installed in this environment. The configured Supabase host could not be resolved, so this local run uses the existing SQLite fallback; it is not a production database substitute.

See [KNOWN_ISSUES.md](KNOWN_ISSUES.md), [TEST_RESULTS.md](TEST_RESULTS.md), and [DEMO_GUIDE.md](DEMO_GUIDE.md) before evaluating readiness.

## Run locally

Backend (PowerShell):

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Configure backend/.env using backend/.env.example; never commit secrets.
python -m uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to the backend origin when it is not the default configured by the frontend. API docs are at `/docs` while the backend is running.

## Database migrations

Back up the selected database before applying migrations. For a new database run `python -m alembic upgrade head` from `backend`. For an existing database created by the original schema, verify its schema first, stamp `001_initial_schema` once, then upgrade. Never stamp an unknown schema. `002_usernames` adds a nullable, unique username column and backfills existing users.

## Features and limits

- Private records are authorized by the authenticated user ID.
- Repository records contain metadata; GitHub OAuth and source checkout are not configured.
- Workspace repair submissions require ZIP/TAR.GZ source archives.
- No push or pull request is made automatically.
- Repair result claims must be interpreted with the runtime blockers in the status reports.
