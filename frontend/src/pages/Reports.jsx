import { useEffect, useState } from "react";
import { Download, RefreshCw } from "lucide-react";
import ReaperMascotLogo from "../components/branding/ReaperMascotLogo";
import { apiService } from "../services/apiService";

export default function Reports({ onNavigate }) {
  const [runs, setRuns] = useState([]);
  const [selected, setSelected] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true); setError("");
      try {
        const result = await apiService.getRuns();
        if (!result.online) throw new Error("Unable to load repair history.");
        const reports = await apiService.listReports();
        if (!active) return;
        const runsById = new Map(result.runs.map(run => [run.id, run]));
        const available = reports.map(report => ({
          report,
          run: runsById.get(report.repair_id) || { id: report.repair_id, repo: report.repair_id, branch: "Not loaded", status: "See saved summary" }
        }));
        setRuns(available); setSelected(available[0]?.run.id || "");
      } catch (err) { if (active) { setRuns([]); setSelected(""); setError(err.message); } }
      finally { if (active) setLoading(false); }
    }
    load(); return () => { active = false; };
  }, [revision]);
  const item = runs.find(entry => entry.run.id === selected);
  function download(format) {
    if (!item) return;
    const {run, report} = item;
    const content = format === "json" ? JSON.stringify({run, report}, null, 2) : `# REAPER Repair Report\n\nRepository: ${run.repo}\nBranch: ${run.branch}\nStatus: ${run.status}\n\n## Summary\n${report.summary}\n\n## Root cause\n${report.root_cause_summary}\n\n## Patch\n${report.patch_summary}\n\n## Security review\n${report.security_review}\n`;
    const url = URL.createObjectURL(new Blob([content], {type: format === "json" ? "application/json" : "text/markdown"}));
    const a = document.createElement("a"); a.href = url; a.download = `reaper-report-${run.id}.${format}`; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return <div className="overview-page animate-page">
    <section className="welcome-section"><div style={{display:"flex",alignItems:"center",gap:16}}><ReaperMascotLogo size={46} glow={true} float={false}/><div><span className="eyebrow">VERIFICATION ARTIFACTS</span><h2>Repair &amp; Verification Reports<span className="accent">.</span></h2><p>Persisted repair evidence from the REAPER engine.</p></div></div><button className="secondary-btn" onClick={() => setRevision(n => n+1)}><RefreshCw size={14}/> Refresh</button></section>
    {loading ? <p>Loading reports…</p> : error ? <p role="alert">{error}</p> : !runs.length ? <section className="panel empty-state-card"><h3>No reports available</h3><p>Reports appear after the engine saves repair evidence.</p><button className="secondary-btn" onClick={() => onNavigate?.("Workspace")}>Open Workspace</button></section> : <div className="reports-layout-grid"><aside className="panel reports-list-panel"><h4>Saved reports ({runs.length})</h4>{runs.map(({run}) => <button key={run.id} className={`report-sidebar-btn ${selected===run.id?"active":""}`} onClick={() => setSelected(run.id)}><strong>{run.repo}</strong><p>{run.status}</p></button>)}</aside>{item && <main className="panel report-detail-panel"><h3>{item.run.repo}</h3><p>Branch: {item.run.branch} · Status: {item.run.status}</p><div className="report-actions-row"><button className="secondary-btn" onClick={() => download("md")}><Download size={14}/> Markdown</button><button className="secondary-btn" onClick={() => download("json")}><Download size={14}/> JSON</button></div>{[["Summary","summary"],["Root cause","root_cause_summary"],["Patch","patch_summary"],["Security review","security_review"]].map(([label,key]) => <section className="report-section-box" key={key}><h4>{label}</h4><p style={{whiteSpace:"pre-wrap"}}>{item.report[key] || "Not recorded"}</p></section>)}<p>Detailed test counts are not provided by the report API.</p></main>}</div>}
  </div>;
}
