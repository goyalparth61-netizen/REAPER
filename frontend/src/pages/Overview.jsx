import { useEffect, useState } from "react";
import { ArrowRight, Activity, GitBranch, CheckCircle2, Layers3, ShieldCheck, ScanSearch, BrainCircuit, Wrench, FileCheck, BookOpen } from "lucide-react";
import ReaperMascotLogo from "../components/branding/ReaperMascotLogo";
import RepairWorkspace from "../components/RepairWorkspace";
import DocumentationModal from "../components/DocumentationModal";
import { apiService } from "../services/apiService";

const stages = [
  [ScanSearch, "Detect", "Find failure signals"],
  [BrainCircuit, "Diagnose", "Isolate root cause"],
  [Wrench, "Repair", "Prepare a patch"],
  [ShieldCheck, "Verify", "Run isolated tests"],
  [FileCheck, "Report", "Review evidence"],
];

export default function Overview({ onNavigate }) {
  const [backend, setBackend] = useState(null);
  const [stats, setStats] = useState(null);
  const [runs, setRuns] = useState(null);
  const [docs, setDocs] = useState(false);
  useEffect(() => {
    let active = true;
    async function refresh() {
      const [status, summary, history] = await Promise.all([apiService.getStatus(), apiService.getStats(), apiService.getRuns()]);
      if (active) { setBackend(status); setStats(summary); setRuns(history); }
    }
    refresh();
    const timer = setInterval(refresh, 10000);
    return () => { active = false; clearInterval(timer); };
  }, []);
  const metrics = [
    [Layers3, "Repair runs", stats?.total_repairs, "All attempts"],
    [Activity, "Active tasks", backend?.online ? backend.active_tasks : null, "Your active sessions"],
    [CheckCircle2, "Verified repairs", stats?.successful_repairs, "Completed test runs"],
    [GitBranch, "Repositories", stats?.total_repositories, "Connected projects"],
  ];
  return (
    <div className="command-deck animate-page">
      <div className="command-page-head">
        <div><h1>Repair workspace</h1><p>Investigate failures, validate fixes, and review your results.</p></div>
        <span className={`command-status ${backend?.online ? "good" : ""}`}><i />{backend === null ? "Connecting" : backend.online ? "Engine online" : "Engine unavailable"}</span>
      </div>
      <section className="command-hero">
        <div className="command-hero-content">
          <div className="command-hero-kicker"><ShieldCheck size={15} /> AUTONOMOUS SOFTWARE REPAIR</div>
          <h2>Find the fault.<br/><span>Forge the fix.</span></h2>
          <p>Turn failing code into a reviewable repair with a coordinated five-agent pipeline and isolated verification.</p>
          <div className="command-actions">
            <button className="command-primary" onClick={() => document.getElementById("repair-workspace")?.scrollIntoView({ behavior: "smooth", block: "start" })}>Start repair <ArrowRight size={17}/></button>
            <button className="command-secondary" onClick={() => onNavigate("Live Agent")}><Activity size={16}/> Live agents</button>
          </div>
        </div>
        <div className="command-hero-art" aria-hidden="true">
          <div className="command-orbit orbit-outer"/><div className="command-orbit orbit-middle"/><div className="command-orbit orbit-inner"/>
          <div className="command-mascot"><ReaperMascotLogo size={176} glow={false} float={false}/></div>
          <div className="command-art-caption"><i/> REAPER CORE</div>
        </div>
      </section>
      <div className="command-metrics">
        {metrics.map(([Icon, label, value, detail]) => <article className="command-metric" key={label}><div><span>{label}</span><Icon size={18}/></div><strong>{value ?? "—"}</strong><small>{detail}</small></article>)}
      </div>
      <section className="command-workspace"><RepairWorkspace onNavigate={onNavigate}/></section>
      <div className="command-lower">
        <section className="command-panel">
          <div className="command-panel-head"><div><h3>Recent repair runs</h3><p>Your latest execution history</p></div><button className="command-link" onClick={() => onNavigate("Repair History")}>All runs <ArrowRight size={15}/></button></div>
          {runs?.online && runs.runs.length ? <div className="command-run-list">{runs.runs.slice(0, 5).map((run, index) => <button className="command-run" key={run.id || run.runId || index} onClick={() => onNavigate("Repair History")}><span><GitBranch size={15}/><b>{run.repo || run.repository || run.repo_name || run.repository_name || "Repair run"}</b></span><small>{run.status || "Unknown"}</small><ArrowRight size={14}/></button>)}</div> : <div className="command-empty"><Layers3 size={26}/><strong>{runs === null ? "Loading activity" : runs.online ? "No runs yet" : "History unavailable"}</strong><p>{runs?.online ? "Your first repair will appear here." : "Connect to the engine to view your runs."}</p></div>}
        </section>
        <section className="command-panel">
          <div className="command-panel-head"><div><h3>Agent pipeline</h3><p>Five stages of a repair</p></div><button className="command-link" onClick={() => setDocs(true)}><BookOpen size={15}/> Guide</button></div>
          <div className="command-pipeline">{stages.map(([Icon, name, description]) => <div key={name}><span><Icon size={17}/></span><div><b>{name}</b><small>{description}</small></div></div>)}</div>
        </section>
      </div>
      <DocumentationModal isOpen={docs} onClose={() => setDocs(false)}/>
    </div>
  );
}
