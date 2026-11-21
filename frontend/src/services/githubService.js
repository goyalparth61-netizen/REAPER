import { apiService } from "./apiService";

/** Repository records are user-scoped database associations; GitHub OAuth is not implemented. */
export const githubService = {
  getStatus() {
    return {
      isConfigured: false,
      isConnected: false,
      isDemo: false,
      username: null,
      repoCount: 0,
      message: "GitHub OAuth is not configured. Use a project archive for source access."
    };
  },
  setDemoMode() {},
  async getRepositories() {
    try {
      const repositories = await apiService.getRepositories();
      return {
        success: true,
        isDemo: false,
        repositories: repositories.map((repo) => ({
          ...repo,
          fullName: repo.full_name,
          defaultBranch: repo.default_branch,
          isDemo: repo.is_demo,
          visibility: repo.is_private ? "private" : "public"
        }))
      };
    } catch (error) {
      return { success: false, isDemo: false, repositories: [], error: error.message };
    }
  },
  async initiateConnection() {
    return { success: false, isDemo: false, message: "GitHub OAuth is not configured." };
  },
  disconnect() {
    return { success: true };
  }
};
