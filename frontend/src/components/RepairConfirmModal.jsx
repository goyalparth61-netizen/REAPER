import { useState } from "react";
import {
  X,
  ShieldCheck,
  GitBranch,
  CheckCircle2,
  ArrowRight,
  Terminal,
  AlertCircle
} from "lucide-react";
import ReaperMascotLogo from "./branding/ReaperMascotLogo";
import { IconStartRepair, IconSafetyCenter } from "./icons/ReaperIcons";
import { apiService } from "../services/apiService";

export default function RepairConfirmModal({
  isOpen,
  onClose,
  repo,
  branch,
  issueDescription,
  onSuccessNavigate
}) {
  const [dispatching, setDispatching] = useState(false);
  const [dispatchResult, setDispatchResult] = useState(null);
  const [dispatchError, setDispatchError] = useState(null);
  const [archiveFile, setArchiveFile] = useState(null);

  if (!isOpen || !repo) return null;

  async function handleConfirmRepair() {
    setDispatching(true);
    setDispatchError(null);
    try {
      if (!archiveFile) throw new Error("Select a ZIP or TAR.GZ archive containing the repository source files.");
      const formData = new FormData();
      formData.append("file", archiveFile);
      formData.append("repo_name", repo.fullName || repo.name);
      formData.append("branch", branch || repo.defaultBranch || "main");
      formData.append("issue_description", issueDescription || "");
      formData.append("repository_id", repo.id);
      const result = await apiService.uploadProjectArchive(formData);

      setDispatchResult(result);
    } catch (err) {
      setDispatchError(err.message || "Failed to reach backend engine.");
    } finally {
      setDispatching(false);
    }
  }

  function handleClose() {
    if (dispatching) return;
    setDispatchResult(null);
    setDispatchError(null);
    onClose();
  }

  return (
    <div className="modal-backdrop" onClick={handleClose} role="dialog" aria-modal="true">
      <div className="modal-card repair-confirm-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <div className="modal-icon zap">
              <IconStartRepair size={22} />
            </div>
            <div>
              <h3>
                {dispatchResult ? "Repair Analysis Result" : "Confirm Repair Operation"}
              </h3>
              <p>Autonomous AI Software Repair Engine</p>
            </div>
          </div>
          {!dispatching && (
            <button className="modal-close-btn" onClick={handleClose} aria-label="Close modal">
              <X size={18} />
            </button>
          )}
        </div>

        <div className="modal-body">
          {dispatchError && (
            <div className="safety-alert-banner" style={{ background: "rgba(239, 68, 68, 0.15)", borderColor: "#EF4444", color: "#FCA5A5", padding: "12px 16px", borderRadius: 8, marginBottom: 16 }}>
              <strong style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <AlertCircle size={16} />
                Dispatch Failed
              </strong>
              <p style={{ margin: "4px 0 0", fontSize: "13px" }}>{dispatchError}</p>
            </div>
          )}

          {dispatchResult ? (
            /* Result State */
            <div className="dispatch-success-view">
              <div className="success-pulse-icon">
                {dispatchResult.status === "COMPLETED" ? <CheckCircle2 size={44} /> : <AlertCircle size={44} />}
              </div>
              <h4>{dispatchResult.status === "COMPLETED" ? "Tests passed — review required" : "Repair is not verified"}</h4>
              <p className="success-sub">
                The backend processed <strong>{repo.fullName || repo.name}</strong>. Review the saved status and report in Repair History.
              </p>

              <div className="run-telemetry-badge">
                <Terminal size={14} />
                <span>Run ID: <code>{dispatchResult.runId}</code></span>
                <span className="status-pill active">STATUS: {dispatchResult.status || "ANALYSING"}</span>
              </div>

            </div>
          ) : dispatching ? (
            /* Dispatching in progress with Custom AI Nexus Symbol */
            <div className="dispatch-loading-view">
              <div className="spinner-large" style={{ display: "grid", placeItems: "center", marginBottom: 12 }}>
                <ReaperMascotLogo size={56} glow={true} float={true} />
              </div>
              <h4>Sending Repair Request</h4>
              <p className="loading-stage-text">Waiting for backend response…</p>
            </div>
          ) : (
            /* Confirmation Form */
            <>
              {/* Target Repo Summary */}
              <div className="target-repo-box">
                <div className="target-repo-header">
                  <span className="eyebrow">TARGET REPOSITORY</span>
                  {repo.isDemo && <span className="demo-tag">[DEMO]</span>}
                </div>
                <div className="target-repo-details">
                  <strong className="repo-title">{repo.fullName || repo.name}</strong>
                  <div className="repo-meta-pills">
                    <span className="meta-pill">
                      <GitBranch size={13} /> {branch || repo.defaultBranch || "main"}
                    </span>
                    <span className="meta-pill">
                      {repo.visibility === "private" ? "Private" : "Public"}
                    </span>
                    {repo.language && (
                      <span className="meta-pill lang">{repo.language}</span>
                    )}
                  </div>
                </div>
              </div>

              {/* Problem Description Summary */}
              <div className="issue-summary-box">
                <span className="eyebrow">DIAGNOSTIC TARGET</span>
                {issueDescription ? (
                  <p className="issue-text">"{issueDescription}"</p>
                ) : (
                  <p className="issue-text placeholder">
                    Automatic Diagnostic: REAPER will inspect failing tests, crash logs, and compiler diagnostics.
                  </p>
                )}
              </div>

              <label className="issue-summary-box" style={{ display: "block" }}>
                <span className="eyebrow">PROJECT ARCHIVE (ZIP OR TAR.GZ)</span>
                <input type="file" accept=".zip,.tar,.gz,.tgz" onChange={(event) => setArchiveFile(event.target.files?.[0] || null)} />
                <small>{archiveFile ? archiveFile.name : "Source files are required; repository metadata alone cannot be analyzed."}</small>
              </label>

              <div className="privacy-note"><AlertCircle size={17}/><p>Remove credentials and confidential files before uploading. Assisted analysis may send selected source excerpts and logs to an external reasoning service.</p></div>
              {/* Safety Guarantees */}
              <div className="safety-guarantees-list">
                <div className="safety-item">
                  <IconSafetyCenter size={16} className="safety-icon" />
                  <span>Isolated sandbox environment (no external network or host access)</span>
                </div>
                <div className="safety-item">
                  <ShieldCheck size={16} className="safety-icon" />
                  <span>Non-destructive: Zero commits to protected branches</span>
                </div>
                <div className="safety-item">
                  <CheckCircle2 size={16} className="safety-icon" />
                  <span>Verification attempts existing tests before a patch is considered verified</span>
                </div>
              </div>
            </>
          )}
        </div>

        <div className="modal-footer">
          {dispatchResult ? (
            <>
              <button className="secondary-button" onClick={handleClose}>
                Done
              </button>
              <button
                className="primary-button glowing"
                onClick={() => {
                  handleClose();
                  if (onSuccessNavigate) onSuccessNavigate("Live Agent");
                }}
              >
                <span>View Live Telemetry</span>
                <ArrowRight size={16} />
              </button>
            </>
          ) : (
            <>
              <button
                className="secondary-button"
                onClick={handleClose}
                disabled={dispatching}
              >
                Cancel
              </button>
              <button
                className="primary-button glowing"
                onClick={handleConfirmRepair}
                disabled={dispatching}
              >
                <IconStartRepair size={16} />
                <span>Confirm & Dispatch Agent</span>
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
