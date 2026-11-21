# System Architecture

## Components

- `frontend/`: React/Vite single-page app, auth context, protected navigation, API and token refresh services.
- `backend/app/main.py`: FastAPI app, compatibility routes, and router registration.
- `backend/app/api/v1/endpoints/`: authentication, repository, repair, report, dashboard, system, and WebSocket APIs.
- `backend/app/services/`: authentication, email, and user statistics.
- `backend/app/repositories/`: SQLAlchemy persistence and user-scoped lookups.
- `backend/app/workflows/repair_orchestrator.py`: staged repair orchestration and approval boundary.
- `backend/app/agents/`: detection, diagnosis, repair, patch review, verification, and reporting components.
- `backend/app/sandbox/`: Docker execution and safe unified-diff application.

## Data flow

The frontend sends a bearer access token to the API. Private endpoints resolve the user and scope reads/mutations by user ID. Repository associations are metadata; the repair workspace requests a ZIP/TAR.GZ archive to supply source. The backend validates and extracts the archive, persists a repair record, and runs the configured workflow. The workflow records stages, diagnosis, patch, verification output, and report where each component executes. GitHub write operations require explicit approval and are not configured.

## Runtime dependencies and blockers

The database engine uses configured PostgreSQL/Supabase first and only falls back when `USE_SQLITE_FALLBACK` is enabled. In the inspected environment the Supabase DNS lookup failed and SQLite fallback was selected. Docker verification is blocked when the Docker CLI/daemon is unavailable. Gemini status indicates configuration, not a provider health check.

See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) and [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
