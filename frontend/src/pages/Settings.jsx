import { useState, useEffect } from "react";
import { KeyRound, LogOut, ShieldCheck, GitBranch } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { apiService } from "../services/apiService";

export default function Settings({ onNavigate }) {
  const { user, logout } = useAuth();
  const [telemetry, setTelemetry] = useState(null);
  const [form, setForm] = useState({ currentPassword:"", newPassword:"", confirmPassword:"" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { apiService.getAgentsStatus().then(setTelemetry); }, []);
  async function changePassword(event) {
    event.preventDefault(); setError("");
    if (form.newPassword !== form.confirmPassword) { setError("New passwords do not match."); return; }
    setBusy(true);
    try { await apiService.changePassword(form); await logout(); }
    catch (cause) { setError(cause.message); }
    finally { setBusy(false); }
  }
  return <div className="command-deck animate-page">
    <div className="command-page-head"><div><h1>Settings</h1><p>Manage your account and view deployment readiness.</p></div><button className="command-secondary" onClick={logout}><LogOut size={16}/> Sign out</button></div>
    <section className="command-panel"><h3>Your account</h3><div className="command-account"><div><small>Name</small><b>{user?.full_name || "—"}</b></div><div><small>Username</small><b>{user?.username || "—"}</b></div><div><small>Email</small><b>{user?.email || "—"}</b></div></div></section>
    <section className="command-panel"><h3><KeyRound size={16}/> Change password</h3><form className="command-form" onSubmit={changePassword}><label>Current password<input type="password" autoComplete="current-password" required value={form.currentPassword} onChange={e=>setForm({...form,currentPassword:e.target.value})}/></label><div className="command-form-grid"><label>New password<input type="password" autoComplete="new-password" minLength={8} required value={form.newPassword} onChange={e=>setForm({...form,newPassword:e.target.value})}/></label><label>Confirm password<input type="password" autoComplete="new-password" minLength={8} required value={form.confirmPassword} onChange={e=>setForm({...form,confirmPassword:e.target.value})}/></label></div>{error && <p role="alert" className="command-form-error">{error}</p>}<div className="command-form-footer"><p>Changing your password ends your current session.</p><button className="command-primary" disabled={busy}>{busy?"Updating…":"Update password"}</button></div></form></section>
    <section className="command-panel"><h3><ShieldCheck size={16}/> Test environment</h3><div className="command-account"><div><small>Isolated runtime</small><b>{!telemetry || telemetry.error?"Unknown":telemetry.docker_sandbox_available?"Available":"Unavailable"}</b></div><div><small>Resource limits</small><b>Deployment-managed</b></div><div><small>Assisted analysis</small><b>{!telemetry || telemetry.error?"Unknown":telemetry.reasoning_configured?"Configured":"Local mode"}</b></div></div></section>
    <section className="command-panel command-panel-head"><div><h3><GitBranch size={16}/> Projects</h3><p>Manage saved repository references. Source access requires an archive upload.</p></div><button className="command-secondary" onClick={()=>onNavigate("Repositories")}>Repositories</button></section>
  </div>;
}
