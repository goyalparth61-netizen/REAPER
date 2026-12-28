# Security Notes

## Implemented

- Passwords are hashed with Argon2; raw passwords are not returned from profile APIs.
- Access JWTs are validated on private routes. Refresh sessions expire and can be revoked/rotated.
- Repository, repair, log, and report lookups enforce authenticated user ownership.
- Authentication routes have an in-process per-IP rate limiter; repair submissions also have a per-account limit.
- Verification cannot be used to log in to an already verified account. Password reset credentials are account-bound and single-use; refresh credentials are hashed at rest and atomically rotated.
- Provider credentials remain server-side and are sent in an upstream request header, not the URL. Authenticated telemetry exposes generic readiness, not provider/model identifiers. Best-effort secret redaction is applied to assisted-analysis prompts and responses.
- API responses have no-store, anti-framing and MIME-sniffing protections. Production disables interactive API documentation and restricts CORS. Frontend production headers are configured for Vercel.
- WebSocket authentication uses an authorization header or negotiated browser subprotocol instead of query-string tokens.
- Archive extraction validates member paths and limits archive expansion.
- Docker execution is designed for non-root, no-network, capability-restricted containers with time/resource limits.
- GitHub writes are not automatic; external integration is disabled until configured and approved.

## Limitations

- Browser tokens use local/session storage and remain exposed to same-origin script compromise; HttpOnly cookie sessions are not implemented.
- Rate limits are process-local and not shared across multiple workers.
- Supabase Row Level Security has not been configured; do not expose the database directly to clients.
- SMTP delivery and live reset/verification depend on valid configuration.
- Set APP_ENV=production and supply a persistent random JWT_SECRET_KEY of at least 32 characters; startup rejects missing or short production secrets. Configure only approved HTTPS frontend origins.
- Provider/model configuration can still be inspected by anyone who has access to the backend source, including a public repository. Browser-visible application routes are not secrets.
- If assisted analysis is enabled, selected source excerpts and failure logs can be processed by an external reasoning service. Redaction is best-effort, not a guarantee. Review data-processing terms and do not submit unauthorized confidential data.
- Frontend production headers and HTTPS must be verified on the deployed host.
- Docker safety controls require runtime verification on a host with Docker available.

Never commit `.env` files or credentials. Rotate any credential that was accidentally exposed.
