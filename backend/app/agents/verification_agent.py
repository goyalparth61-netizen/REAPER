from pathlib import Path
from typing import Any, Dict

from app.agents.base_agent import BaseAgent, AgentOutput
from app.sandbox.docker_sandbox import sandbox


class VerificationAgent(BaseAgent):
    """Require a failing Python test baseline and passing post-patch tests."""

    __test__ = False

    def __init__(self):
        super().__init__("VerificationAgent")

    def run(self, context: Dict[str, Any]) -> AgentOutput:
        diff = context.get("patch", {}).get("diff_content", "")
        workspace = context.get("workspace_dir")
        # Use the same trusted test runner in both fresh containers. This
        # release supports Python/pytest projects, not arbitrary commands.
        command = "python -I -B -m pytest -q -p no:cacheprovider"
        baseline = None
        patched = None

        def output(status, reason, *, approved=True, available=True):
            verified = status == "PASSED"
            results = [("Baseline", baseline), ("Post-patch", patched)]
            exit_code = patched.exit_code if patched else baseline.exit_code if baseline else 1
            return AgentOutput(
                agent_name=self.name,
                confidence=0.98 if verified else 0.85,
                data={
                    "verified": verified,
                    "policy_approved": approved,
                    "sandbox_available": available,
                    "baseline_reproduced": bool(baseline and baseline.exit_code == 1 and not baseline.passed),
                    "baseline_exit_code": baseline.exit_code if baseline else None,
                    "post_patch_exit_code": patched.exit_code if patched else None,
                    "exit_code": exit_code,
                    "duration": sum(result.duration_seconds for _, result in results if result),
                    "stdout": "\n".join(f"[{phase}] exit={result.exit_code}\n{result.stdout}" for phase, result in results if result),
                    "stderr": "\n".join([reason, *[f"[{phase}] {result.stderr}" for phase, result in results if result and result.stderr]]),
                    "regression_passed": verified,
                    "test_suite_status": status,
                    "recommendation": "REVIEW_WITH_HUMAN" if verified else reason,
                },
            )

        if any(token in diff for token in ("eval(", "exec(", "__import__", "os.system", "http://", "ftp://")):
            return output("POLICY_REJECTED", "Patch rejected by static safety policy.", approved=False, available=sandbox.is_docker_available())
        if not workspace or not Path(workspace).is_dir():
            return output("UNVERIFIED_NO_SOURCE", "No source workspace; no test can be reproduced.", available=sandbox.is_docker_available())
        if not diff.strip():
            return output("UNVERIFIED_NO_PATCH", "No patch was generated.", available=sandbox.is_docker_available())

        baseline = sandbox.execute_test(command, workspace_source_dir=workspace)
        if not baseline.sandbox_available:
            return output("UNVERIFIED_NO_DOCKER", "Docker sandbox or verification image is unavailable.", available=False)
        if baseline.exit_code == 0:
            return output("BASELINE_ALREADY_PASSES", "Original tests pass; the reported failure was not reproduced.")
        # pytest exits 1 for failed tests, 2-5 for interruption, internal or
        # usage errors, or no tests. Docker/runtime failures must not be
        # interpreted as evidence of a reproduced defect.
        if baseline.exit_code != 1 or baseline.passed:
            return output("BASELINE_NOT_REPRODUCED", "Baseline did not produce a failing pytest test result.")

        patched = sandbox.execute_test(command, patch_content=diff, workspace_source_dir=workspace)
        if not patched.sandbox_available:
            return output("UNVERIFIED_NO_DOCKER", "Docker sandbox became unavailable before post-patch tests.", available=False)
        if patched.passed and patched.exit_code == 0:
            return output("PASSED", "Baseline tests failed and post-patch tests passed; human review remains required.")
        return output("FAILED", "Post-patch application or tests failed.")
