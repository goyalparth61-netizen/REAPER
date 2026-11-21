# API Documentation

FastAPI OpenAPI UI: `/docs`; OpenAPI JSON: `/openapi.json`.

Private endpoints require `Authorization: Bearer <access-token>`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Create an account |
| POST | `/api/v1/auth/login` | Login by email or username |
| POST | `/api/v1/auth/refresh` | Rotate refresh session |
| POST | `/api/v1/auth/logout` | Revoke refresh session(s) |
| POST | `/api/v1/auth/forgot-password` | Request reset email |
| POST | `/api/v1/auth/reset-password` | Consume reset token |
| POST | `/api/v1/auth/change-password` | Change current password |
| GET | `/api/v1/auth/me` | Current user profile |
| GET/POST | `/api/v1/repositories` | List/create current user's repository associations |
| GET/DELETE | `/api/v1/repositories/{id}` | Read/remove an owned association |
| GET/POST | `/api/v1/repairs` | List/create current user's repair records |
| POST | `/api/v1/repairs/upload` | Validate archive and create/run repair workflow; optional owned `repository_id` form field |
| GET | `/api/v1/repairs/{id}` | Owned repair details |
| GET | `/api/v1/repairs/{id}/logs` | Owned repair stage logs |
| GET | `/api/v1/repairs/{id}/report` | Owned repair report |
| GET | `/api/v1/reports` | Current user's reports |
| GET | `/api/v1/dashboard/stats` | Current user's dashboard metrics |

There are legacy `/api/auth/*`, `/api/repair`, `/api/runs`, and `/api/repositories` compatibility routes in `backend/app/main.py`; they also require authentication where private. Check OpenAPI for current request and response schemas. Archive processing is synchronous in the current upload endpoint. GitHub integration and report downloads/retries are not implemented as production-ready operations.
