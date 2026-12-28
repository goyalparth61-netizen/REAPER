from app.agents.code_understanding_agent import CodeUnderstandingAgent, read_source


def test_source_context_reads_real_function(tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "sample.py").write_text("def value():\n    return 1\n")
    output = CodeUnderstandingAgent().run({
        "workspace_dir": str(tmp_path),
        "root_cause": {"target_file": "/container/src/sample.py", "target_line": 2}
    }).data
    assert output["target_file"] == "project/sample.py"
    assert output["source_available"] and output["ast_tree_valid"]
    assert output["surrounding_function"] == "value"
    assert "return 1" in output["source_code"]


def test_source_context_rejects_traversal_and_ambiguity(tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "sample.py").write_text("first")
    (tmp_path / "sample.py").write_text("second")
    assert read_source(str(tmp_path), "../sample.py") == (None, "")
    assert read_source(str(tmp_path), "/container/sample.py") == (None, "")
    assert read_source(str(tmp_path), ".env") == (None, "")
