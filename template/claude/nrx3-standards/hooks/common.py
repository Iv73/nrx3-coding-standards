"""Shared helpers for the NRX3 standards hooks.

The hooks read the JSON event Claude Code sends on stdin, decide, and answer with an exit code and, when useful,
JSON on stdout. See the Claude Code hooks reference (https://code.claude.com/docs/en/hooks).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
KIT_DIR = HOOKS_DIR.parent
CONFIG_PATH = KIT_DIR / "config.json"

IS_WINDOWS = os.name == "nt"

# File extension -> kind of file the hooks handle. ".sql" files are handled when the project enables "tsql" or
# "postgresql" (config.json "programmingLanguages"); the SQLFluff dialect comes from "sqlDialect".
EXTENSIONS = {
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".ts": "ts-js", ".tsx": "ts-js", ".mts": "ts-js", ".cts": "ts-js",
    ".js": "ts-js", ".jsx": "ts-js", ".mjs": "ts-js", ".cjs": "ts-js",
    ".sql": "sql",
}
# Web files formatted by Prettier and linted by ESLint only in Angular projects (templates and styles).
ANGULAR_EXTRA = {".html", ".css", ".scss"}

# Language categories of the charter (agent-conduct.md, AG-06), in display order.
HUMAN_LANGUAGE_CATEGORIES = {
    "code": "code and identifiers",
    "comments": "comments in code",
    "tests": "automated tests",
    "references": "working documents: References",
    "intent": "working documents: Intent",
    "technicalDocs": "technical documentation",
    "userDocs": "user documentation",
    "humanCommunication": "communication with the human",
    "commits": "commit messages",
    "ui": "user interface",
}
LIFECYCLES = ("pre-release", "released")

# Files of the kit and of the project's standards configuration: only an explicit human decision changes them.
PROTECTED_PATHS = (
    ".claude/nrx3-standards/",
    ".claude/rules/nrx3-standards/",
    ".claude/agents/standards-reviewer.md",
    ".claude/skills/architecture-design/",
    ".claude/settings.json",
)

DEFAULT_CONFIG = {
    "programmingLanguages": [],
    "lifecycle": None,
    "humanLanguages": {key: None for key in HUMAN_LANGUAGE_CATEGORIES},
    "workingDocs": {"references": None, "intent": None},
    "verifyCommands": [],
    "allowedHistoryNames": [],
    "allowedHistoryPatterns": [],
    "sqlDialect": "tsql",
    "missingTool": "warn",
    "maxStopBlocks": 3,
    "typeCheck": False,
    "commandTimeoutSeconds": 300,
    "exclude": [],
}

MAX_TOOL_OUTPUT = 3000
MAX_TOTAL_OUTPUT = 9000


def read_event() -> dict:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        return json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return {}


def load_config() -> dict:
    config = dict(DEFAULT_CONFIG)
    try:
        config.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        pass
    return config


def project_dir(event: dict) -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env).resolve()
    # The kit lives in <project>/.claude/nrx3-standards/hooks.
    return KIT_DIR.parent.parent


def language_of(path: Path, config: dict) -> str | None:
    """Language key for a file, or None when the kit does not handle it in this project."""
    ext = path.suffix.lower()
    languages = set(config.get("programmingLanguages", []))
    lang = EXTENSIONS.get(ext)
    if lang == "ts-js" and not languages & {"ts-js", "angular", "react"}:
        return None
    if lang == "sql" and not languages & {"tsql", "postgresql"}:
        return None
    if lang and lang not in ("ts-js", "sql") and lang not in languages:
        return None
    if lang is None and ext in ANGULAR_EXTRA and "angular" in languages:
        return "ts-js"
    return lang


def _glob_to_regex(pattern: str) -> re.Pattern:
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
            continue
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        if c == "*":
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("^" + "".join(out) + "$", re.IGNORECASE)


def relative(path: Path, root: Path) -> str | None:
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return None


def is_protected(rel_path: str | None) -> bool:
    return rel_path is not None and any(
        rel_path == p.rstrip("/") or rel_path.startswith(p) for p in PROTECTED_PATHS)


def is_excluded(path: Path, root: Path, config: dict) -> bool:
    try:
        rel = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return True  # outside the project: never touch it
    return any(_glob_to_regex(p).match(rel) for p in config.get("exclude", []))


def find_up(start: Path, root: Path, predicate) -> Path | None:
    """First directory from start up to root (inclusive) for which predicate(dir) is true."""
    current = start if start.is_dir() else start.parent
    root = root.resolve()
    while True:
        if predicate(current):
            return current
        if current == root or current.parent == current:
            return None
        current = current.parent


def node_bin(package_dir: Path, name: str) -> str | None:
    folder = package_dir / "node_modules" / ".bin"
    for candidate in ([name + ".cmd", name] if IS_WINDOWS else [name]):
        path = folder / candidate
        if path.exists():
            return str(path)
    return None


def which(name: str) -> str | None:
    return shutil.which(name)


def run(cmd: list[str], cwd: Path, timeout: int) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, timeout=timeout,
        )
        return proc.returncode, proc.stdout.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s: {' '.join(cmd)}"
    except OSError as error:
        return 127, f"could not run {cmd[0]}: {error}"


def trim(text: str, limit: int = MAX_TOOL_OUTPUT) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit] + "\n... (output truncated)"


def state_dir(event: dict) -> Path:
    session = re.sub(r"[^A-Za-z0-9_-]", "_", str(event.get("session_id", "no-session")))[:80]
    folder = Path(tempfile.gettempdir()) / "nrx3-standards" / session
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def notice_once(event: dict, key: str) -> bool:
    """True the first time a notice key is seen in this session."""
    marker = state_dir(event) / ("notice-" + re.sub(r"[^A-Za-z0-9_-]", "_", key))
    if marker.exists():
        return False
    marker.write_text("1", encoding="utf-8")
    return True


def record_edit(event: dict, path: str) -> None:
    """Remember that the agent changed a file since its last accepted stop (AG-35 report check)."""
    with open(state_dir(event) / "edited-files", "a", encoding="utf-8") as handle:
        handle.write(path + "\n")


def edited_files(event: dict) -> list[str]:
    path = state_dir(event) / "edited-files"
    return [l for l in path.read_text(encoding="utf-8").splitlines() if l] if path.exists() else []


def clear_edits(event: dict) -> None:
    (state_dir(event) / "edited-files").unlink(missing_ok=True)


def emit(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload))
    sys.stdout.flush()
