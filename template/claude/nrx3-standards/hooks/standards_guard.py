"""NRX3 standards, PreToolUse hook: changes to the standards need a human.

The project's standards configuration (lifecycle, languages, working documents, build and test commands), the kit's
rules, hooks and reviewer, and .claude/settings.json change only by an explicit human decision (agent-conduct.md,
AG-04, AG-07, AG-10). For a Write or Edit on one of those files, or a shell command that looks like it writes to
one, the hook answers "ask": Claude Code shows the change to the human, who approves or refuses it.

The shell check is a pattern match on the command text: it catches the usual ways to write a file, not every
possible one. The independent reviewer and the human review stay the last line.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common as c

WRITE_HINTS = re.compile(
    r"(>|\btee\b|\bsed\b[^|;&]*\s-i|\bmv\b|\bcp\b|\brm\b|\bdel\b|\btruncate\b|\bdd\b|\bpython\d?\b|\bnode\b|\bperl\b|"
    r"\bSet-Content\b|\bAdd-Content\b|\bOut-File\b|\bRemove-Item\b|\bMove-Item\b|\bCopy-Item\b|\bNew-Item\b)",
    re.IGNORECASE,
)

REASON = ("{target} belongs to the project's NRX3 standards. Only an explicit human decision changes the lifecycle, "
          "the languages, the working documents, the build and test commands or the rules (AG-04, AG-07, AG-10). "
          "Approve only if you asked for this change.")


def ask(target: str) -> None:
    c.emit({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": REASON.format(target=target),
    }})


def main() -> int:
    event = c.read_event()
    root = c.project_dir(event)
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}

    if tool in ("Write", "Edit"):
        file_path = tool_input.get("file_path")
        if file_path:
            rel = c.relative(Path(file_path), root)
            if c.is_protected(rel):
                ask(rel)
        return 0

    if tool == "Bash":
        command = str(tool_input.get("command", ""))
        normalized = command.replace("\\", "/")
        hits = [p for p in c.PROTECTED_PATHS if p.rstrip("/") in normalized]
        if hits and WRITE_HINTS.search(command):
            ask(hits[0].rstrip("/"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        # Fail safe: when the guard cannot decide, the human decides.
        c.emit({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"NRX3 standards guard could not check this call ({error}).",
        }})
        sys.exit(0)
