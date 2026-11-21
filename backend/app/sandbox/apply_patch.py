"""Apply a validated unified diff inside the disposable Docker workspace only."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def _target(root: Path, name: str) -> Path:
    relative = PurePosixPath(name)
    if relative.is_absolute() or not relative.parts or any(part in ("..", "") for part in relative.parts):
        raise ValueError("Patch contains an unsafe file path")
    target = root.joinpath(*relative.parts)
    resolved = target.resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Patch target escapes the sandbox workspace")
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Patch targets may not traverse symlinks")
    if not resolved.is_file():
        raise ValueError("Patch target is not a regular file")
    return resolved


def apply_unified_diff(root: Path, diff_path: Path) -> None:
    lines = diff_path.read_text(encoding="utf-8").splitlines(keepends=True)
    index = 0
    changes = 0
    while index < len(lines):
        if not lines[index].startswith("--- "):
            index += 1
            continue
        if index + 1 >= len(lines) or not lines[index + 1].startswith("+++ "):
            raise ValueError("Malformed unified diff headers")
        path = lines[index + 1][4:].strip().split("\t", 1)[0]
        if path.startswith("b/"):
            path = path[2:]
        elif path.startswith("a/"):
            path = path[2:]
        target = _target(root, path)
        original = target.read_text(encoding="utf-8").splitlines(keepends=True)
        output: list[str] = []
        source_index = 0
        index += 2
        while index < len(lines) and lines[index].startswith("@@ "):
            match = HUNK.match(lines[index])
            if not match:
                raise ValueError("Malformed unified diff hunk header")
            old_start = int(match.group(1))
            old_count = int(match.group(2) or "1")
            wanted_source = max(old_start - 1, 0)
            if wanted_source < source_index or wanted_source > len(original):
                raise ValueError("Diff hunks are out of order or outside the file")
            output.extend(original[source_index:wanted_source])
            source_index = wanted_source
            consumed_old = consumed_new = 0
            index += 1
            while index < len(lines) and not lines[index].startswith(("@@ ", "--- ")):
                line = lines[index]
                if line.startswith("\\ No newline"):
                    index += 1
                    continue
                if not line or line[0] not in " +-":
                    raise ValueError("Malformed diff hunk line")
                content = line[1:]
                if line[0] in " -":
                    if source_index >= len(original) or original[source_index] != content:
                        raise ValueError("Patch context does not match the source file")
                    source_index += 1
                    consumed_old += 1
                if line[0] in " +":
                    output.append(content)
                    consumed_new += 1
                index += 1
            if consumed_old != old_count or consumed_new != int(match.group(4) or "1"):
                raise ValueError("Patch hunk line counts are inconsistent")
            changes += 1
        output.extend(original[source_index:])
        if changes == 0:
            raise ValueError("Unified diff contains no applicable hunks")
        temporary = target.with_name(target.name + ".reaper-tmp")
        temporary.write_text("".join(output), encoding="utf-8")
        os.replace(temporary, target)
    if changes == 0:
        raise ValueError("Unified diff contains no file changes")


def main() -> int:
    try:
        workspace = Path("/workspace").resolve()
        apply_unified_diff(workspace, Path(sys.argv[1]))
        command = " ".join(sys.argv[2:])
        completed = subprocess.run(command, cwd=workspace, shell=True, text=True, capture_output=True)
        sys.stdout.write(completed.stdout)
        sys.stderr.write(completed.stderr)
        return completed.returncode
    except Exception as exc:
        sys.stderr.write(f"Sandbox patch or test failure: {type(exc).__name__}: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
