import { useState } from "react";
import { X, Plus, GitBranch, AlertCircle } from "lucide-react";
import { apiService } from "../services/apiService";

export default function GitHubConnectModal({ isOpen, onClose, onStatusChange }) {
  const [form, setForm] = useState({ owner: "", name: "", default_branch: "main", language: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  if (!isOpen) return null;

  function update(event) {
    setForm((value) => ({ ...value, [event.target.name]: event.target.value }));
    setError("");
  }

  async function addRepository(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      await apiService.createRepository({
        owner: form.owner.trim(),
        name: form.name.trim(),
        default_branch: form.default_branch.trim() || "main",
        language: form.language.trim() || null
      });
      setForm({ owner: "", name: "", default_branch: "main", language: "" });
      onStatusChange?.();
      onClose();
    } catch (cause) {
      setError(cause.message || "Could not add repository.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="repo-add-title">
      <div className="modal-card" onClick={(event) => event.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <div className="modal-icon github"><Plus size={20} /></div>
            <div><h3 id="repo-add-title">Add a Repository</h3><p>Save a repository reference to your account</p></div>
          </div>
          <button className="modal-close-btn" onClick={onClose} aria-label="Close dialog"><X size={18} /></button>
        </div>
        <form className="modal-body auth-form" onSubmit={addRepository}>
          <p style={{ color: "var(--text-sage)", fontSize: 13 }}>
            GitHub OAuth is not connected. Adding a reference does not fetch source code; upload a project archive to provide files for repair.
          </p>
          <label className="auth-field">Owner
            <input name="owner" value={form.owner} onChange={update} required maxLength={255} placeholder="organization or account" />
          </label>
          <label className="auth-field">Repository name
            <input name="name" value={form.name} onChange={update} required maxLength={255} placeholder="project-name" />
          </label>
          <label className="auth-field">Primary branch
            <span className="auth-input-wrapper"><GitBranch size={15} /><input name="default_branch" value={form.default_branch} onChange={update} maxLength={100} /></span>
          </label>
          <label className="auth-field">Language (optional)
            <input name="language" value={form.language} onChange={update} maxLength={100} placeholder="Python" />
          </label>
          {error && <p role="alert" style={{ color: "#FCA5A5", display: "flex", gap: 8 }}><AlertCircle size={16} />{error}</p>}
          <div className="modal-footer">
            <button type="button" className="secondary-button" onClick={onClose} disabled={loading}>Cancel</button>
            <button type="submit" className="primary-button glowing" disabled={loading}>
              {loading ? "Adding…" : "Add Repository"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
