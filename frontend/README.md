# REAPER frontend

React and Vite command console for REAPER.

## Local development

Run the backend on port 8000, then run `npm ci` and `npm run dev` in this directory. The development proxy forwards relative /api requests to the backend. For separately hosted production, set `VITE_API_BASE_URL` to the public HTTPS REAPER backend origin. Never set provider credentials or other secrets in a VITE_ variable: these are public browser bundle inputs.

## Verification

Run `npm run lint` and `npm run build`. Production source maps are disabled. Vercel security headers are configured in vercel.json; verify them after deployment. Browser-visible application endpoints are not secret.

The workspace uses saved repository references plus source archive uploads. OAuth is not connected by default. Telemetry reflects the signed-in account and reports unavailable states instead of fabricated activity.
