import ast
from pathlib import Path, PurePosixPath
from typing import Any, Dict

from app.agents.base_agent import BaseAgent, AgentOutput

SOURCE_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java"}
MAX_SOURCE_BYTES = 65_536


def read_source(workspace: str | None, filename: str | None) -> tuple[str | None, str]:
    """Resolve a source file inside an uploaded workspace, never the host."""
    if not workspace or not filename or not isinstance(filename, str):
        return None, ""
    root = Path(workspace).resolve()
    # Tracebacks may contain absolute container paths; use only their basename
    # for a unique workspace match, never open an absolute path from a log.
    relative = PurePosixPath(filename.replace("\\", "/"))
    if ".." in relative.parts or relative.suffix.lower() not in SOURCE_SUFFIXES:
        return None, ""

    def safe_file(path: Path) -> bool:
        try:
            return (
                path.resolve().is_relative_to(root)
                and path.is_file()
                and not any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root))
            )
        except OSError:
            return False

    candidate = root.joinpath(*relative.parts) if not relative.is_absolute() else None
    if candidate is None or not safe_file(candidate):
        # Archives often include a top-level repository directory.
        matches = [p for p in root.rglob(relative.name) if safe_file(p)]
        if len(matches) != 1:
            return None, ""
        candidate = matches[0]
    try:
        with candidate.open("rb") as source:
            data = source.read(MAX_SOURCE_BYTES + 1)
        if len(data) > MAX_SOURCE_BYTES:
            return None, ""
        return candidate.relative_to(root).as_posix(), data.decode("utf-8")
    except (OSError, UnicodeError):
        return None, ""


class CodeUnderstandingAgent(BaseAgent):
    def __init__(self):
        super().__init__("CodeUnderstandingAgent")

    def run(self, context: Dict[str, Any]) -> AgentOutput:
        diagnosis = context.get("root_cause", {})
        target, source = read_source(context.get("workspace_dir"), diagnosis.get("target_file"))
        data: Dict[str, Any] = {
            "target_file": target,
            "source_available": target is not None,
            "source_code": source,
            "ast_tree_valid": None,
            "surrounding_function": None,
        }
        if target and target.endswith(".py"):
            try:
                tree = ast.parse(source)
                data["ast_tree_valid"] = True
                line = diagnosis.get("target_line", 1)
                functions = [
                    node for node in ast.walk(tree)
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and node.lineno <= line <= (node.end_lineno or node.lineno)
                ]
                if functions:
                    data["surrounding_function"] = max(functions, key=lambda node: node.lineno).name
            except SyntaxError:
                data["ast_tree_valid"] = False
        return AgentOutput(agent_name=self.name, confidence=0.95 if target else 0.0, data=data)
