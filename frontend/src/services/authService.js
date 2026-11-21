/** Backend-only authentication. An unavailable API must never create a fake user or token. */
const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "reaper_auth_token";
const USER_KEY = "reaper_auth_user";

async function request(path, { method = "POST", body, token } = {}, allowRefresh = true) {
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method,
      headers: {
        ...(body ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      ...(body ? { body: JSON.stringify(body) } : {}),
      signal: AbortSignal.timeout(8000)
    });
  } catch {
    throw new Error("REAPER backend is unavailable. No local account or session was created.");
  }
  const data = await response.json().catch(() => ({}));
  if (response.status === 401 && allowRefresh && !path.endsWith("/auth/refresh") && !path.endsWith("/auth/logout")) {
    const refreshToken = localStorage.getItem("reaper_refresh_token") || sessionStorage.getItem("reaper_refresh_token");
    if (refreshToken) {
      const rotated = await request("/api/v1/auth/refresh", { body: { refresh_token: refreshToken } }, false);
      const { user } = authService.getSession();
      authService.setSession(rotated.access_token, rotated.user || user, Boolean(localStorage.getItem(TOKEN_KEY)), rotated.refresh_token);
      return request(path, { method, body, token: rotated.access_token }, false);
    }
  }
  if (!response.ok) throw new Error(data.detail || `Authentication request failed (HTTP ${response.status}).`);
  return data;
}

export const authService = {
  async checkBackendHealth() {
    try {
      const res = await fetch(`${API_BASE}/api/health`, { signal: AbortSignal.timeout(2000) });
      return res.ok;
    } catch {
      return false;
    }
  },
  async signup({ fullName, username, email, password, confirmPassword }) {
    return request("/api/auth/signup", {
      body: { full_name: fullName.trim(), username: username?.trim(), email: email.trim().toLowerCase(), password, confirm_password: confirmPassword }
    });
  },
  async login({ email, password, rememberMe = false }) {
    const data = await request("/api/auth/login", {
      body: { identifier: email.trim(), password, remember_me: rememberMe }
    });
    if (data.token && data.user) this.setSession(data.token, data.user, rememberMe, data.refresh_token);
    return data;
  },
  async verifyEmail({ email, code }) {
    const data = await request("/api/auth/verify-email", { body: { email: email.trim().toLowerCase(), code: code.trim() } });
    if (data.token && data.user) this.setSession(data.token, data.user, true, data.refresh_token);
    return data;
  },
  async resendVerification({ email }) {
    return request("/api/auth/resend-verification", { body: { email: email.trim().toLowerCase() } });
  },
  async forgotPassword({ email }) {
    return request("/api/auth/forgot-password", { body: { email: email.trim().toLowerCase() } });
  },
  async resetPassword({ email, token, newPassword }) {
    return request("/api/auth/reset-password", {
      body: { email: email.trim().toLowerCase(), token: token.trim(), new_password: newPassword }
    });
  },
  setSession(token, user, rememberMe, refreshToken) {
    const storage = rememberMe ? localStorage : sessionStorage;
    const other = rememberMe ? sessionStorage : localStorage;
    other.removeItem(TOKEN_KEY);
    other.removeItem(USER_KEY);
    other.removeItem("reaper_refresh_token");
    storage.setItem(TOKEN_KEY, token);
    storage.setItem(USER_KEY, JSON.stringify(user));
    if (refreshToken) storage.setItem("reaper_refresh_token", refreshToken);
    else storage.removeItem("reaper_refresh_token");
  },
  getSession() {
    const token = localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY);
    const userStr = localStorage.getItem(USER_KEY) || sessionStorage.getItem(USER_KEY);
    let user = null;
    if (userStr) {
      try { user = JSON.parse(userStr); } catch { this.clearSession(); }
    }
    return { token, user, isAuthenticated: Boolean(token && user) };
  },
  async restoreSession() {
    const session = this.getSession();
    if (!session.isAuthenticated) return null;
    try {
      const profile = await request("/api/v1/auth/me", { method: "GET", token: session.token });
      const current = this.getSession();
      const refreshToken = localStorage.getItem("reaper_refresh_token") || sessionStorage.getItem("reaper_refresh_token");
      this.setSession(current.token, profile, Boolean(localStorage.getItem(TOKEN_KEY)), refreshToken);
      return { ...current, user: profile };
    } catch {
      this.clearSession();
      return null;
    }
  },
  clearSession() {
    for (const storage of [localStorage, sessionStorage]) {
      storage.removeItem(TOKEN_KEY);
      storage.removeItem(USER_KEY);
      storage.removeItem("reaper_refresh_token");
    }
  },
  async logout() {
    const { token } = this.getSession();
    const refreshToken = localStorage.getItem("reaper_refresh_token") || sessionStorage.getItem("reaper_refresh_token");
    try {
      if (token) await request("/api/auth/logout", { token, ...(refreshToken ? { body: { refresh_token: refreshToken } } : {}) });
    } finally {
      this.clearSession();
    }
    return { success: true };
  }
};
