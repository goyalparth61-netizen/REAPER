import { useEffect, useState } from "react";
import { ShieldCheck, LockKeyhole, ScanEye, FileCheck, KeyRound, AlertTriangle, Server } from "lucide-react";
import { apiService } from "../services/apiService";

const safeguards = [
  [LockKeyhole, "Account isolation", "Repair records, reports and agent activity are scoped to the signed-in account."],
  [KeyRound, "Session protection", "Server-side authentication, expiring access tokens and single-use refresh rotation."],
  [ShieldCheck, "Isolated verification", "Tests run in restricted containers when the sandbox is available."],
  [FileCheck, "Human review", "A proposed patch is not proof of correctness. Review the diff and test results before applying it."],
  [ScanEye, "Minimal disclosure", "Public telemetry does not reveal provider credentials or model configuration."],
  [Server, "Controlled execution", "Repair requests are rate-limited and archives are checked before execution."],
];
export default function SafetyCenter() {
  const [data, setData] = useState(null);
  useEffect(() => { let active = true; apiService.getAgentsStatus().then(value => { if (active) setData(value); }); return () => { active = false; }; }, []);
  return <div className="command-deck animate-page">
    <div className="command-page-head"><div><h1>Safety center</h1><p>Execution safeguards and privacy controls.</p></div></div>
    <section className="command-monitor"><div className="monitor-icon"><ShieldCheck size={32}/></div><div><h2>Verification boundary</h2><p>Repairs cannot be verified without a working isolated test environment.</p></div><span className={`command-status ${data && !data.error && data.docker_sandbox_available ? "good" : ""}`}><i/>{!data ? "Checking" : data.error ? "Unknown" : data.docker_sandbox_available ? "Sandbox available" : "Sandbox unavailable"}</span></section>
    <div className="command-agents">{safeguards.map(([Icon, title, copy]) => <article className="command-panel agent-panel" key={title}><span className="agent-icon"><Icon size={25}/></span><h3>{title}</h3><p>{copy}</p></article>)}</div>
    <section className="command-panel privacy-note"><AlertTriangle size={22}/><div><h3>Before uploading source code</h3><p>When assisted analysis is enabled, selected source excerpts and failure logs may be sent to a configured external reasoning service. Do not upload credentials or confidential material unless authorized. Ask your deployment administrator about data handling and service details.</p></div></section>
  </div>;
}
