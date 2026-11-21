# Security Audit

Date: 2026-11-21 (Asia/Calcutta)

## Implemented and covered

- Argon2 password hashing; profiles do not return password hashes.
- Authenticated ownership checks for repository, repair, log, report, and dashboard queries.
- Access JWT validation, refresh session rotation/revocation, and per-IP auth rate limiting.
- Removed built-in shared demo account creation and fixed demo OTP/reset bypasses.
- Password reset tokens are hashed before storage; email service no longer logs token values.
- Archive extraction validates paths, symlinks, size limits, and traversal attempts.
- Docker execution refuses host fallback and requests restricted container flags; unified diffs are validated/applied inside the container runner.
- GitHub writes are not automatic and the integration is not configured.
- Production startup now requires an explicit JWT secret with at least 32 characters; development uses an ephemeral process secret when unset.

## Remaining risks

- Browser tokens remain in local/session storage, making XSS a session risk.
- Rate limits are process-local, not shared among workers.
- Supabase RLS is not configured; API checks currently enforce ownership.
- Docker flags and diff application have unit/source coverage but were not run on a Docker host.
- The default SQLite fallback is for local development; Supabase resolution failed in this environment.
- SMTP-dependent flows require a functioning SMTP service.
- Security tests do not constitute a penetration test or hostile archive fuzzing.

## Status

**Not production-ready.** Account and ownership safeguards improved and the backend suite passes (25 tests), but runtime database and sandbox integrations need validation on their target services.
