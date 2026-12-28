import { useEffect, useState } from "react";
import { Activity, RefreshCw, ScanSearch, BrainCircuit, Wrench, ShieldCheck, FileCheck, ArrowRight } from "lucide-react";
import { apiService } from "../services/apiService";

const agents = [
  ["detection_agent", ScanSearch, "Detection", "Extract failure signals and trace frames."],
  ["diagnosis_agent", BrainCircuit, "Diagnosis", "Identify likely causes of the failure."],
  ["repair_agent", Wrench, "Repair", "Generate targeted patch candidates."],
  ["verification_agent", ShieldCheck, "Verification", "Validate candidates in an isolated test environment."],
  ["reporting_agent", FileCheck, "Reporting", "Record repair evidence and review outcomes."],
];

export default function LiveAgent({ onNavigate }) {
  const [data, setData] = useState(null);
  const [status, setStatus] = useState(null);
  async function refresh() {
    const [telemetry, engine] = await Promise.all([apiService.getAgentsStatus(), apiService.getStatus()]);
    setData(telemetry); setStatus(engine);
  }
  useEffect(() => {
    refresh();
    const timer = setInterval(refresh, 5000);
    return () => clearInterval(timer);
  }, []);
  const connected = Boolean(data && !data.error && status?.online);
  return <div className="command-deck animate-page">
    <div className="command-page-head"><div><h1>Live agent telemetry</h1><p>Monitor the five agents working on your repair jobs.</p></div><button className="command-secondary" onClick={refresh}><RefreshCw size={15}/> Refresh</button></div>
    <section className="command-monitor">
      <div className="monitor-icon"><Activity size={32}/></div>
      <div><span className={`command-status ${connected ? "good" : ""}`}><i/>{connected ? "Connected" : data ? "Unavailable" : "Connecting"}</span><h2>{connected ? status.state === "BUSY" ? "Processing repairs" : "Ready for a repair" : "Awaiting engine connection"}</h2><p>{connected ? `${status.active_tasks} active repair jobs in your account` : "Live telemetry will appear when the engine responds."}</p></div>
      <div className="monitor-checks"><span>Assisted analysis <b>{connected ? data.reasoning_configured ? "Configured" : "Local mode" : "—"}</b></span><span>Isolated tests <b>{connected ? data.docker_sandbox_available ? "Available" : "Unavailable" : "—"}</b></span></div>
    </section>
    <div className="command-agents">{agents.map(([key, Icon, name, description]) => { const state = connected ? data.agents?.[key]?.status || "UNKNOWN" : "UNKNOWN"; return <article className="command-panel agent-panel" key={key}><div className="agent-card-top"><span className="agent-icon"><Icon size={25}/></span><span className={`command-status ${state === "RUNNING" ? "good" : ""}`}><i/>{state}</span></div><h3>{name}</h3><p>{description}</p><div className="agent-card-foot">{state === "BLOCKED" ? "Verification requires an available sandbox." : state === "RUNNING" ? "Currently processing your repair." : state === "IDLE" ? "Waiting for assigned work." : state === "DISABLED" ? "Disabled by deployment configuration." : "No current telemetry."}</div></article>; })}</div>
    <section className="command-panel command-panel-head"><div><h3>Repair history</h3><p>Inspect individual jobs, logs and verification reports.</p></div><button className="command-primary" onClick={() => onNavigate("Repair History")}>View history <ArrowRight size={16}/></button></section>
  </div>;
}
