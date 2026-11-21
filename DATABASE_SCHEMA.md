# Database Schema

SQLAlchemy models are in `backend/app/models/`; Alembic migrations are in `backend/migrations/versions/`.

| Table | Purpose / links |
|---|---|
| users | account profile, unique email and nullable unique username |
| sessions | refresh session, expiry, revocation, user foreign key |
| verification_tokens | email verification code and expiry |
| password_reset_tokens | hashed reset token, expiry and use timestamp |
| repositories | user-owned repository metadata |
| repair_jobs | user-owned repair session; optional repository reference with `SET NULL` |
| repair_stages | timestamped stage records per repair |
| ai_diagnoses | diagnosis per repair |
| generated_patches | generated unified diff per repair |
| test_executions | verification output per repair |
| repair_reports | report per repair |
| audit_logs | action/resource metadata and optional user reference |

User and repository lookups for private endpoints are scoped in backend queries. Existing SQLite fallback database `backend/reaper.db` was verified against the initial schema and migrated additively to `002_usernames`; user rows were preserved. Migration state is environment-specific. Supabase RLS policies have not been configured or verified; API authorization is currently the enforcement layer.

For fresh local setup, run `python -m alembic upgrade head` from `backend`. For a pre-existing schema without Alembic metadata, first verify the schema against `001_initial_schema`; only then stamp that revision and upgrade. Back up before migration. Do not downgrade or reset databases containing user data.
