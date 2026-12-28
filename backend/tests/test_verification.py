import os
import pytest

from app.agents.verification_agent import VerificationAgent
from app.sandbox.docker_sandbox import SandboxResult, sandbox

DIFF = "--- a/sample.py\n+++ b/sample.py\n@@ -1,2 +1,2 @@\n def value():\n-    return 1\n+    return 2\n"


def result(code, available=True):
    return SandboxResult(code, "tests", "", 0.1, code == 0, available)


@pytest.mark.parametrize("baseline,patched,status", [
    (0, 0, "BASELINE_ALREADY_PASSES"),
    (2, 0, "BASELINE_NOT_REPRODUCED"),
    (5, 0, "BASELINE_NOT_REPRODUCED"),
    (1, 1, "FAILED"),
    (1, 0, "PASSED"),
])
def test_verification_requires_reproduced_failure(tmp_path, monkeypatch, baseline, patched, status):
    calls = []

    def fake(command, patch_content=None, workspace_source_dir=None):
        calls.append((command, patch_content, workspace_source_dir))
        return result(patched if patch_content else baseline)

    monkeypatch.setattr(sandbox, "execute_test", fake)
    output = VerificationAgent().run({"workspace_dir": str(tmp_path), "patch": {"diff_content": DIFF}}).data
    assert output["test_suite_status"] == status
    assert output["verified"] == (status == "PASSED")
    assert len(calls) == (2 if baseline == 1 else 1)
    if len(calls) == 2:
        assert calls[0][0] == calls[1][0]
        assert calls[0][1] is None and calls[1][1] == DIFF


def test_verification_no_source_never_executes(monkeypatch):
    monkeypatch.setattr(sandbox, "is_docker_available", lambda: True)
    monkeypatch.setattr(sandbox, "execute_test", lambda *a, **k: pytest.fail("unexpected test execution"))
    output = VerificationAgent().run({"patch": {"diff_content": DIFF}}).data
    assert output["test_suite_status"] == "UNVERIFIED_NO_SOURCE"
    assert not output["verified"]


def test_verification_docker_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "execute_test", lambda *a, **k: result(125, available=False))
    output = VerificationAgent().run({"workspace_dir": str(tmp_path), "patch": {"diff_content": DIFF}}).data
    assert output["test_suite_status"] == "UNVERIFIED_NO_DOCKER"
    assert not output["verified"]


@pytest.mark.skipif(os.getenv("REAPER_RUN_DOCKER_TESTS") != "1", reason="Explicit Docker integration opt-in required")
def test_real_docker_baseline_and_repair(tmp_path):
    # Trusted fixture, never runs untrusted source on the host.
    assert sandbox.is_docker_available(), "Build sandbox.Dockerfile and start Docker first."
    (tmp_path / "sample.py").write_text("def value():\n    return 1\n")
    (tmp_path / "test_sample.py").write_text("from sample import value\n\ndef test_value():\n    assert value() == 2\n")
    result = VerificationAgent().run({"workspace_dir": str(tmp_path), "patch": {"diff_content": DIFF}}).data
    assert result["verified"], result
    assert result["baseline_exit_code"] == 1
    assert result["post_patch_exit_code"] == 0
    assert (tmp_path / "sample.py").read_text() == "def value():\n    return 1\n"


def test_uploaded_archive_persists_unverified_report(client, monkeypatch):
    import io
    import zipfile
    from app.core.security import create_access_token
    from app.integrations.gemini_service import gemini_service

    monkeypatch.setattr(gemini_service, "is_available", lambda: False)
    monkeypatch.setattr(sandbox, "is_docker_available", lambda: False)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("sample.py", "def value():\n    return 1\n")
        zf.writestr("test_sample.py", "from sample import value\ndef test_value():\n    assert value() == 2\n")
    headers = {"Authorization": f"Bearer {create_access_token('test@reaper.ai', 'usr-test-01')}"}
    response = client.post(
        "/api/v1/repairs/upload", headers=headers,
        files={"file": ("fixture.zip", archive.getvalue(), "application/zip")},
        data={"repo_name": "fixture", "issue_description": "AssertionError in sample.py:2"}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "UNVERIFIED_NO_DOCKER", body
    report = client.get(f"/api/v1/repairs/{body['runId']}/report", headers=headers)
    assert report.status_code == 200
    assert "UNVERIFIED_NO_DOCKER" in report.json()["summary"]
    listing = client.get("/api/v1/reports", headers=headers)
    assert any(item["repair_id"] == body["runId"] for item in listing.json())
