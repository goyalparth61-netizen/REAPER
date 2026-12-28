import { useEffect, useState } from "react";
import { GitBranch, Plus, ArrowRight, ShieldCheck, RefreshCw } from "lucide-react";
import { githubService } from "../services/githubService";
import GitHubConnectModal from "./GitHubConnectModal";
import RepairConfirmModal from "./RepairConfirmModal";

export default function RepairWorkspace({ onNavigate }) {
  const [repositories, setRepositories] = useState([]);
  const [selected, setSelected] = useState("");
  const [issue, setIssue] = useState("");
  const [branch, setBranch] = useState("");
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [addOpen, setAddOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const repo = repositories.find(item => String(item.id) === selected);
  async function refresh() {
    setBusy(true); setError("");
    try {
      const response = await githubService.getRepositories();
      if (!response.success) throw new Error(response.error || "Unable to load repositories.");
      setRepositories(response.repositories);
      let saved = null;
      try { saved = JSON.parse(localStorage.getItem("reaper_selected_repo")); } catch {}
      const preferred = response.repositories.find(item => String(item.id) === selected || item.id === saved?.id) || response.repositories[0];
      setSelected(preferred ? String(preferred.id) : "");
      setBranch(preferred?.defaultBranch || "main");
    } catch (cause) { setError(cause.message); setRepositories([]); setSelected(""); }
    finally { setBusy(false); }
  }
  useEffect(() => { refresh(); }, []);
  return <section className="repair-workspace-card command-repair" id="repair-workspace">
    <div className="command-panel-head"><div><h3>New repair</h3><p>Select a project and describe the failure. You'll upload its source archive before execution.</p></div><button className="command-secondary" type="button" onClick={() => setAddOpen(true)}><Plus size={16}/> Add repository</button></div>
    <form onSubmit={event => { event.preventDefault(); if (repo) setConfirmOpen(true); }} className="command-form">
      <div className="command-form-grid"><label>Repository <select value={selected} disabled={busy || !repositories.length} onChange={event => { const id = event.target.value; setSelected(id); setBranch(repositories.find(item => String(item.id) === id)?.defaultBranch || "main"); }}><option value="">{busy ? "Loading repositories…" : "Select a repository"}</option>{repositories.map(item => <option key={item.id} value={String(item.id)}>{item.fullName || item.name}</option>)}</select></label><label>Branch <input value={branch} onChange={event => setBranch(event.target.value)} disabled={!repo} maxLength={100} placeholder="main" required/></label></div>
      {error && <div className="command-form-error" role="alert">{error}<button type="button" className="command-link" onClick={refresh}><RefreshCw size={14}/> Retry</button></div>}
      {!busy && !error && !repositories.length && <p className="command-form-help"><GitBranch size={16}/> Add your first repository reference to continue.</p>}
      <label>Failure description <span>(optional)</span><textarea rows={4} value={issue} onChange={event => setIssue(event.target.value)} maxLength={10000} placeholder="Paste a stack trace or describe the failing behavior. Remove tokens and credentials first."/></label>
      <div className="command-form-footer"><p><ShieldCheck size={17}/> Source archive required · Test verification · Review before applying</p><button type="submit" className="command-primary" disabled={!repo || busy}>Continue to upload <ArrowRight size={16}/></button></div>
    </form>
    <GitHubConnectModal isOpen={addOpen} onClose={() => setAddOpen(false)} onStatusChange={refresh}/>
    <RepairConfirmModal isOpen={confirmOpen} onClose={() => setConfirmOpen(false)} repo={repo} branch={branch} issueDescription={issue} onSuccessNavigate={onNavigate}/>
  </section>;
}
