<div align="center">
  <img src="public/branding/reaper-logo-dark.svg" alt="REAPER" width="280" />

# REAPER
### Autonomous Software Repair Engine · CiPher

**Detect. Diagnose. Repair. Verify.**

![React](https://img.shields.io/badge/React-UI-10b981?style=flat-square&logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Engine-047857?style=flat-square&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-Agents-064e3b?style=flat-square&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)

</div>

## Mission

REAPER explores AI-assisted software repair through a multi-agent pipeline and an Obsidian Emerald dashboard. Submit a source archive, inspect the repair investigation, review proposed changes and examine persisted verification evidence. Untrusted code is never executed directly on the host as a fallback.

## Architecture

```mermaid
flowchart LR
  UI[React dashboard] --> API[FastAPI]
  API --> D[Detection]
  D --> A[Diagnosis]
  A --> R[Repair]
  R --> V[Review and verification]
  V --> P[Persisted report]
  API --> DB[(Database)]
  P --> DB
  V --> H[Human approval required]
```

## Capabilities

| Module | Implementation |
| --- | --- |
| Workspace | ZIP/TAR.GZ source ingestion with validation |
| Agent engine | Detection, diagnosis, repair, verification and reporting |
| Authentication | Argon2, JWT, refresh sessions and user-scoped records |
| History | Authenticated repair records and status filters |
| Reports | Persisted summaries, root causes, patch and security review; JSON/Markdown export |
| Sandbox | Failing pytest baseline + passing post-patch tests in separate containers; fail closed if unavailable |
| GitHub | Repository metadata only; no automatic pushes or pull requests |

## Quick start (PowerShell)

Backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Configure .env; use SQLite for local development.
python -m uvicorn app.main:app --reload
```

Frontend (separate terminal):

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`; API documentation: `http://localhost:8000/docs`.

## Verification and deployment

```powershell
cd backend
python -m pytest -q
```

```powershell
cd frontend
npm run lint
npm run build
```

For opt-in local Docker verification, run from `backend` on a Docker-capable host:

```powershell
docker build -f sandbox.Dockerfile -t reaper-verification:local .
$env:ENABLE_DOCKER_SANDBOX="true"
$env:REAPER_RUN_DOCKER_TESTS="1"
python -m pytest tests/test_verification.py -q
```

The verification image includes Python and pytest. REAPER requires tests to fail before a patch and pass afterward; already-passing tests, missing tests, missing source, and unavailable Docker do not count as success. Both runs use independent disposable workspaces. Passing uploaded tests is evidence, not a guarantee of correctness or safety; human review is required.

For hosted deployment configure the frontend API origin, backend CORS origin, persistent database and JWT secret. Docker verification requires a suitably isolated Docker-capable worker; a normal web host does not guarantee this capability. Do not expose the Docker socket to untrusted workloads.

See [deployment guide](docs/DEPLOYMENT_GUIDE.md), [API documentation](API_DOCUMENTATION.md), [security policy](SECURITY.md), [known issues](KNOWN_ISSUES.md) and [validation status](TEST_RESULTS.md). This is a development-stage project, not a verified production repair service. Live AI, hosted database, Docker execution and GitHub OAuth require separate configuration and validation.

## License

[MIT](LICENSE) · Built by CiPher.
