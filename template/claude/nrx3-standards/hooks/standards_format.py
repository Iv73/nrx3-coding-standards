"""NRX3 standards, PostToolUse hook: format the file Claude just wrote or edited.

Records the file as changed by the agent (the stop hook then asks for the AG-35 report), then runs the formatter of
the file's language on that file only. Never blocks (NRX3 hook H4). When a formatter fails, or is missing, Claude gets
a short note so it can act.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common as c


def rust_edition(file: Path, root: Path) -> str:
    crate = c.find_up(file, root, lambda d: (d / "Cargo.toml").exists())
    if crate:
        match = re.search(r'^\s*edition\s*=\s*"(\d{4})"', (crate / "Cargo.toml").read_text("utf-8", "replace"), re.M)
        if match:
            return match.group(1)
    return "2021"


def format_file(file: Path, lang: str, root: Path, config: dict, event: dict) -> str | None:
    """Format one file. Returns a note for Claude, or None."""
    timeout = int(config.get("commandTimeoutSeconds", 300))
    ext = file.suffix.lower()

    if lang == "csharp":
        tool = c.which("dotnet")
        if not tool:
            return missing(event, "dotnet", "C# formatting skipped: the .NET SDK (dotnet) is not on PATH.")
        cmd = [tool, "format", "whitespace", str(file.parent), "--folder", "--include", file.name]
        cwd = file.parent
    elif lang == "go":
        tool = c.which("gofmt")
        if not tool:
            return missing(event, "gofmt", "Go formatting skipped: gofmt is not on PATH.")
        cmd, cwd = [tool, "-w", str(file)], file.parent
    elif lang == "rust":
        tool = c.which("rustfmt")
        if not tool:
            return missing(event, "rustfmt", "Rust formatting skipped: rustfmt is not on PATH.")
        cmd, cwd = [tool, "--edition", rust_edition(file, root), str(file)], file.parent
    elif lang == "sql":
        tool = c.which("sqlfluff")
        if not tool:
            return missing(event, "sqlfluff", "SQL formatting skipped: sqlfluff is not on PATH (pip install sqlfluff).")
        has_config = c.find_up(file, root, lambda d: (d / ".sqlfluff").exists()) is not None
        cmd = [tool, "fix", str(file)] + ([] if has_config else ["--dialect", config.get("sqlDialect", "tsql")])
        cwd = file.parent
    elif lang == "ts-js":
        package = c.find_up(file, root, lambda d: c.node_bin(d, "prettier") is not None)
        if not package:
            return None  # Prettier is optional: the project may format another way.
        cmd = [c.node_bin(package, "prettier"), "--write", "--log-level", "warn", str(file)]
        cwd = package
    else:
        return None

    code, output = c.run(cmd, cwd, timeout)
    if code == 0:
        return None
    if lang == "sql" and code == 1:
        # sqlfluff fix exits 1 when violations it cannot fix remain.
        return f"sqlfluff fixed what it could in {file.name}; remaining issues:\n{c.trim(output, 1500)}"
    return f"Formatter for {file.name} exited with code {code}:\n{c.trim(output, 1500)}"


def missing(event: dict, tool: str, message: str) -> str | None:
    return message + " Ask the user to install it." if c.notice_once(event, "format-" + tool) else None


def main() -> int:
    event = c.read_event()
    config = c.load_config()
    root = c.project_dir(event)
    file_path = (event.get("tool_input") or {}).get("file_path")
    if not file_path:
        return 0
    file = Path(file_path)
    if c.relative(file, root) is not None:
        c.record_edit(event, str(file))
    if not file.is_file() or c.is_excluded(file, root, config):
        return 0
    lang = c.language_of(file, config)
    if not lang:
        return 0
    note = format_file(file, lang, root, config, event)
    if note:
        c.emit({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                       "additionalContext": "NRX3 standards: " + note}})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # A formatting hook must never break the session.
        print(f"NRX3 standards format hook error: {error}", file=sys.stderr)
        sys.exit(0)
