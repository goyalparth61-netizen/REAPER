# Known Issues and Blockers

- Supabase DNS resolution failed during the audit; SQLite fallback is active for this local backend run. Hosted persistence has not been verified.
- Docker CLI/daemon is unavailable, so isolated patch verification is not exercised end to end.
- GitHub OAuth and source checkout are not configured. Repository records contain metadata only; workspace repair requires an uploaded archive.
- Offline patch generation is generic and may not fit actual source. Baseline failure and post-patch pass checks are implemented for Python/pytest; real container execution still needs validation.
- Gemini status reflects configuration rather than a live health check; real provider output quality is not established.
- Email verification and password reset require functioning SMTP delivery.
- Browser access/refresh tokens use local/session storage; HttpOnly cookie sessions are not implemented.
- Rate limiting is in-process and per-IP, not shared across workers.
- Some requested features remain incomplete: advanced history filters/date sorting, repair rerun, files-repaired metrics, active-session management, last-login tracking, profile editing, and durable asynchronous upload jobs.
- Frontend lint exits 0 with four warnings.

## Update (2026-12-25)

Reports now use persisted API data and export JSON/Markdown rather than fabricated verification results. Repair history now supplies authentication. Archive upload handling and container packaging were hardened. Frontend build remains unverified in this environment. The in-process worker is not a durable queue; other infrastructure blockers remain.

## Update (2026-12-28)

- The previous December patch is recovered. Frontend build and lint now run successfully.
- Baseline/patched test decisions are covered with mocks; there is an opt-in real Docker smoke test in CI. The local execution environment lacks Docker, so the smoke test is not locally verified.
- The verifier supports Python/pytest with only preinstalled dependencies, not arbitrary project dependency installation or proof of repair correctness. Uploaded tests can be incomplete or misleading; Docker is not a substitute for production isolation and review.
- Workspace source excerpts are now resolved and parsed from uploaded files; unresolved, ambiguous or oversized files are not read. Offline patch synthesis still uses generic templates and is not guaranteed to apply.
