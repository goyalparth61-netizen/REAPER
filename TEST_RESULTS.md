# Test Results — REAPER audit

Verification date: 2026-11-21 (Asia/Calcutta)

| Check | Status | Evidence / limit |
|---|---|---|
| Backend tests | PASS | `python -m pytest tests -q`: 25 passed in 4.95s |
| Frontend production build | PASS | `npm run build`: Vite transformed 2,108 modules |
| Frontend lint | PASS with warnings | `npm run lint`: exit 0; 4 warnings (three effect state updates, one context export) |
| Ownership coverage | PASS (unit/API tests) | Private endpoint and cross-user resource tests included; not a production penetration test |
| Password/reset coverage | PASS (unit/API tests) | Hashing and demo bypass rejection checks included |
| Archive patch utilities | PASS (unit tests) | Safe unified diff and traversal checks; actual Docker execution not exercised |
| Migration | PASS | Existing SQLite schema verified; additive username migration applied without dropping tables or rows |
| Supabase connectivity | BLOCKED | DNS failure; existing SQLite fallback selected |
| Docker end-to-end | BLOCKED | Docker CLI/daemon unavailable |
| Browser acceptance | NOT RUN | No full browser flow completed |
| Real AI repair | NOT VERIFIED | Full source diagnosis/patch/reproduction/sandbox result not established |

## 2026-12-25 update

- Backend pytest: 30 passed (including five new archive validation cases).
- Python compileall and API service JavaScript syntax check passed.
- Frontend npm dependency installation failed in this environment; build and lint not verified.
- Docker image build, live provider, hosted database, GitHub publication and end-to-end browser flow not verified.

## 2026-12-28 update

- Backend: 40 passed, 1 skipped (explicit Docker integration opt-in), 1 dependency deprecation warning. The tests include source-path confinement, actual Python AST context, baseline and post-patch decision gates, and authenticated archive-to-report persistence with Docker unavailable.
- Frontend: npm ci, Vite build (2,108 modules), and lint succeeded; four existing lint warnings remain.
- Docker: unavailable in the local execution environment. A prebuilt pytest sandbox image definition and opt-in integration test are included; CI configuration requests real Docker execution. A passing mocked test does not establish actual isolation or end-to-end verification.
- Live Gemini, hosted PostgreSQL, SMTP, actual browser acceptance and deployment remain unverified.
