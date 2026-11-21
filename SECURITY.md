# Security Notes

## Implemented

- Passwords are hashed with Argon2; raw passwords are not returned from profile APIs.
- Access JWTs are validated on private routes. Refresh sessions expire and can be revoked/rotated.
- Repository, repair, log, and report lookups enforce authenticated user ownership.
- Authentication routes have an in-process per-IP rate limiter.
- Archive extraction validates member paths and limits archive expansion.
- Docker execution is designed for non-root, no-network, capability-restricted containers with time/resource limits.
- GitHub writes are not automatic; external integration is disabled until configured and approved.

## Limitations

- Browser tokens use local/session storage and remain exposed to same-origin script compromise; HttpOnly cookie sessions are not implemented.
- Rate limits are process-local and not shared across multiple workers.
- Supabase Row Level Security has not been configured; do not expose the database directly to clients.
- SMTP delivery and live reset/verification depend on valid configuration.
- The runtime's default JWT secret must be replaced with a strong secret outside development.
- Docker safety controls require runtime verification on a host with Docker available.

Never commit `.env` files or credentials. Rotate any credential that was accidentally exposed.
