import { useState, useEffect, useCallback } from "react";
import {
  GitBranch,
  Search,
  RefreshCw,
  ShieldCheck,
  Plus
} from "lucide-react";
import {
  IconRepo,
  IconSafetyCenter,
  IconAnalyse,
  IconStartRepair
} from "../components/icons/ReaperIcons";
import ReaperMascotLogo from "../components/branding/ReaperMascotLogo";
import { githubService } from "../services/githubService";
import GitHubConnectModal from "../components/GitHubConnectModal";

export default function Repositories({ onNavigate }) {
  const [search, setSearch] = useState("");
  const [authStatus, setAuthStatus] = useState(githubService.getStatus());
  const [repositories, setRepositories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadError, setLoadError] = useState("");
  const [isModalOpen, setIsModalOpen] = useState(false);

  const loadRepos = useCallback(async () => {
    const status = githubService.getStatus();
    setAuthStatus(status);
    setLoading(true);
    setLoadError("");
    try {
      const res = await githubService.getRepositories();
      if (res.success) {
        setRepositories(res.repositories);
      } else setLoadError(res.error || "Could not load your repositories.");
    } catch (error) {
      setLoadError(error.message || "Could not load your repositories.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadRepos();
  }, [loadRepos, authStatus.isConnected, authStatus.isDemo]);

  const filteredRepos = repositories.filter(
    (r) =>
      r.name.toLowerCase().includes(search.toLowerCase()) ||
      r.owner.toLowerCase().includes(search.toLowerCase()) ||
      (r.language && r.language.toLowerCase().includes(search.toLowerCase()))
  );

  function handleSelectAndRepair(repo) {
    // Store selected repo in localStorage so Workspace can pick it up immediately
    try {
      localStorage.setItem("reaper_selected_repo", JSON.stringify(repo));
    } catch {}
    if (onNavigate) {
      onNavigate("Workspace");
    }
  }

  return (
    <div className="overview-page repositories-page animate-page">
      {/* Welcome Header */}
      <section className="welcome-section">
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <ReaperMascotLogo size={46} glow={true} float={false} />
          <div>
            <span className="eyebrow">SOURCE CONTROL REPOSITORIES</span>
            <h2 style={{ fontFamily: "'Space Grotesk', sans-serif" }}>
              Your Projects<span className="accent">.</span>
            </h2>
            <p>
              Choose any project for REAPER to inspect, find what went wrong, and test fixes safely.
            </p>
          </div>
        </div>
        <button
          className="action-btn emerald-btn"
          onClick={() => setIsModalOpen(true)}
          style={{ display: "inline-flex", alignItems: "center", gap: 8 }}
        >
          <Plus size={16} />
          <span>Add Repository</span>
        </button>
      </section>

      {/* KPI Metric Cards */}
      <section className="repository-summary">
        <div className="panel repo-summary-card hover-lift">
          <div className="stat-icon">
            <IconRepo size={20} />
          </div>
          <div>
            <strong>{repositories.length}</strong>
            <span>Available Projects</span>
          </div>
        </div>

        <div className="panel repo-summary-card hover-lift">
          <div className="stat-icon">
            <IconAnalyse size={20} />
          </div>
          <div>
            <strong>Metadata</strong>
            <span>Source access</span>
          </div>
        </div>

        <div className="panel repo-summary-card hover-lift">
          <div className="stat-icon">
            <IconSafetyCenter size={20} />
          </div>
          <div>
            <strong>Approval</strong>
            <span>GitHub actions</span>
          </div>
        </div>
      </section>

      {/* Main Repository Explorer Panel */}
      <section className="panel repository-panel">
        <div className="panel-heading">
          <div>
            <span className="eyebrow">ACCESSIBLE CODEBASES</span>
            <h3>Connected Projects</h3>
          </div>
          <span className="repo-count">{repositories.length} total</span>
        </div>

        {/* Search Bar */}
        <div className="repo-search">
          <Search size={17} style={{ color: "var(--text-sage)" }} />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search projects by name, owner or language (e.g. Python, TypeScript)..."
            aria-label="Search repositories"
          />
        </div>

        {loading ? (
          <div className="repo-loading-box" style={{ margin: "32px 0", textAlign: "center" }}>
            <RefreshCw size={24} className="spinning" style={{ color: "var(--accent-emerald)", margin: "0 auto 12px" }} />
            <p style={{ color: "var(--text-sage)", margin: 0 }}>Loading your repository records…</p>
          </div>
        ) : loadError ? (
          <div className="repo-empty" role="alert"><p>{loadError}</p></div>
        ) : repositories.length === 0 ? (
          <div className="repo-empty">
            <h3 style={{ color: "var(--text-ivory)", margin: "14px 0 6px" }}>No projects connected yet</h3>
            <p style={{ color: "var(--text-sage)", maxWidth: "460px", margin: "0 auto 16px" }}>
              Add a repository reference, then upload its archive to provide source files for a repair.
            </p>

            <div className="repo-requirements" style={{ marginBottom: 20 }}>
              <div><IconSafetyCenter size={15} /> Read-only code inspection</div>
              <div><IconSafetyCenter size={15} /> All tests run in isolated sandboxes</div>
              <div><IconRepo size={15} /> GitHub actions remain disabled</div>
            </div>

            <button
              className="action-btn emerald-btn"
              onClick={() => setIsModalOpen(true)}
              style={{ display: "inline-flex", alignItems: "center", gap: 8, margin: "0 auto" }}
            >
              <Plus size={16} />
              <span>Add Repository</span>
            </button>
          </div>
        ) : filteredRepos.length === 0 ? (
          <div className="repo-empty">
            <p style={{ color: "var(--text-sage)" }}>No matching projects found for "{search}".</p>
          </div>
        ) : (
          <div className="activity-table-wrap">
            <table className="activity-table">
              <thead>
                <tr>
                  <th>PROJECT NAME</th>
                  <th>VISIBILITY</th>
                  <th>DEFAULT BRANCH</th>
                  <th>LANGUAGE</th>
                  <th>STATUS</th>
                  <th>ACTION</th>
                </tr>
              </thead>
              <tbody>
                {filteredRepos.map((repo) => (
                  <tr key={repo.id}>
                    <td>
                      <div className="repo-name">
                        <IconRepo size={16} />
                        <strong style={{ color: "var(--text-ivory)" }}>{repo.fullName}</strong>
                      </div>
                    </td>
                    <td>
                      <span className="status-pill status-completed">
                        {repo.visibility === "private" ? "Private association" : "Public association"}
                      </span>
                    </td>
                    <td>
                      <span className="branch-badge">
                        <GitBranch size={12} /> {repo.defaultBranch || "main"}
                      </span>
                    </td>
                    <td>
                      <span style={{ color: "var(--text-sage)" }}>{repo.language || "Multi-language"}</span>
                    </td>
                    <td>
                      <span style={{ color: "var(--accent-emerald)", fontSize: "12px", display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <ShieldCheck size={13} />
                        Archive required
                      </span>
                    </td>
                    <td>
                      <button
                        className="secondary-btn"
                        style={{ padding: "6px 12px", fontSize: "12px", display: "inline-flex", alignItems: "center", gap: 6 }}
                        onClick={() => handleSelectAndRepair(repo)}
                        title="Start repair with this project"
                      >
                        <IconStartRepair size={13} />
                        <span>Repair Project</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Helpful Safety Note Footer */}
      <div className="repo-note">
        <IconSafetyCenter size={16} />
        <span>
          GitHub OAuth is not configured. These records store repository metadata only; upload an archive before requesting source analysis.
        </span>
      </div>

      <GitHubConnectModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onStatusChange={() => {
          setAuthStatus(githubService.getStatus());
          loadRepos();
        }}
      />
    </div>
  );
}
