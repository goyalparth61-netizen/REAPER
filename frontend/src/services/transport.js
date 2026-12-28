// No third-party service configuration is needed by the browser.
export const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const TOKEN = "reaper_auth_token";
const REFRESH = "reaper_refresh_token";
let pendingRefresh;
export function accessToken() {
  return localStorage.getItem(TOKEN) || sessionStorage.getItem(TOKEN);
}
export async function rotateSession(rejectedToken) {
  const current = accessToken();
  // Another request may already have rotated these credentials.
  if (current && rejectedToken && current !== rejectedToken) return current;
  if (pendingRefresh) return pendingRefresh;
  const storage = localStorage.getItem(TOKEN) ? localStorage : sessionStorage;
  const refresh = storage.getItem(REFRESH);
  if (!refresh) return null;
  pendingRefresh = (async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/refresh`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refresh }), signal: AbortSignal.timeout(8000)
      });
      if (!res.ok) return null;
      const data = await res.json();
      if (!data.access_token || !data.refresh_token || storage.getItem(REFRESH) !== refresh) return null;
      storage.setItem(TOKEN, data.access_token);
      storage.setItem(REFRESH, data.refresh_token);
      return data.access_token;
    } catch { return null; }
    finally { pendingRefresh = null; }
  })();
  return pendingRefresh;
}
