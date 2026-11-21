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
