# Known Issues and Blockers

- Supabase DNS resolution failed during the audit; SQLite fallback is active for this local backend run. Hosted persistence has not been verified.
- Docker CLI/daemon is unavailable, so isolated patch verification is not exercised end to end.
- GitHub OAuth and source checkout are not configured. Repository records contain metadata only; workspace repair requires an uploaded archive.
- Offline patch generation is generic and may not fit actual source. Baseline failure reproduction and post-patch verification are incomplete.
- Gemini status reflects configuration rather than a live health check; real provider output quality is not established.
- Email verification and password reset require functioning SMTP delivery.
- Browser access/refresh tokens use local/session storage; HttpOnly cookie sessions are not implemented.
- Rate limiting is in-process and per-IP, not shared across workers.
- Some requested features remain incomplete: advanced history filters/date sorting, repair rerun, downloadable reports, files-repaired metrics, active-session management, last-login tracking, profile editing, and durable asynchronous upload jobs.
- Frontend lint exits 0 with four warnings.
