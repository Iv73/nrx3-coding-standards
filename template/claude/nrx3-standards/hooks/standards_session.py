"""NRX3 standards, SessionStart hook: inject the project's context.

Runs at session start, on resume, after /clear and after a compaction. Whatever it prints becomes context that Claude
sees, so the lifecycle, the language configuration and the working documents survive every one of those events
(agent-conduct.md, AG-07, AG-32, AG-33). When a parameter is not set, Claude is told to ask the human before any
other work. Never blocks.
"""

from __future__ import annotations

import sys

import common as c


def describe(values) -> str:
    if values is None:
        return "NOT SET"
    if not values:
        return "none (not applicable to this project)"
    return ", ".join(values) if isinstance(values, list) else str(values)


def main() -> int:
    event = c.read_event()
    config = c.load_config()
    source = event.get("source", "startup")
    lines = [
        f"NRX3 standards: project context (session event: {source}). Source of truth: "
        ".claude/nrx3-standards/config.json; rules: .claude/rules/nrx3-standards/agent-conduct.md.",
    ]
    missing = []

    lifecycle = config.get("lifecycle")
    if lifecycle == "pre-release":
        lines.append("Lifecycle: pre-release. AG-11 and AG-12 apply: a replaced decision disappears from every active "
                     "artifact; no compatibility code, transition adapter, changelog or old/new wording.")
    elif lifecycle == "released":
        lines.append("Lifecycle: released. AG-13 applies: compatibility, migrations and deprecations only for a real "
                     "obligation toward users, integrations or data.")
    else:
        missing.append("lifecycle (pre-release or released)")

    lines.append("Languages by category (AG-06 to AG-09; only an explicit human decision changes them):")
    human = config.get("humanLanguages") or {}
    for key, label in c.HUMAN_LANGUAGE_CATEGORIES.items():
        value = human.get(key)
        lines.append(f"- {label}: {describe(value)}")
        if value is None:
            missing.append(f"language for '{label}'")

    docs = config.get("workingDocs") or {}
    lines.append("Working documents, sources of truth (AG-31, AG-32); read those relevant to the task:")
    for key, label in (("references", "References"), ("intent", "Intent")):
        value = docs.get(key)
        lines.append(f"- {label}: {describe(value)}")
        if value is None:
            missing.append(f"location of the {label} documents (or 'none')")

    commands = config.get("verifyCommands") or []
    if commands:
        names = ", ".join(cmd.get("name") or cmd.get("command", "?") for cmd in commands)
        lines.append(f"Build and test commands run before you may stop: {names}.")
    else:
        lines.append("No build or test command is configured: say so in your Definition of Done when you could not "
                     "run them yourself.")

    allowed = config.get("allowedHistoryNames") or []
    if allowed:
        lines.append("Names accepted despite a history word (AG-19): " + ", ".join(allowed) + ".")
    patterns = config.get("allowedHistoryPatterns") or []
    if patterns:
        lines.append("Name patterns accepted despite a history word (AG-19, regular expressions): "
                     + ", ".join(str(pattern) for pattern in patterns) + ".")

    lines.append("Before acting, check the real state of the project (files, git status). Your memory of earlier "
                 "turns never outranks these artifacts (AG-32).")
    if missing:
        lines.append("MISSING PROJECT PARAMETERS: " + "; ".join(missing) + ". Before any other work, ask the human for "
                     "them, then propose the change to config.json; the guard hook will ask the human to approve it. "
                     "Never guess them.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # Context injection must never break the session.
        print(f"NRX3 standards: the project context could not be loaded ({error}). Tell the user, and read "
              ".claude/nrx3-standards/config.json yourself before working.")
        sys.exit(0)
