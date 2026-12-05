"""Deterministic charter checks on what the working tree adds (agent-conduct.md).

They are pattern matches on file names and on added lines, nothing more: they catch the usual spellings of
leftovers, hidden problems and history names, not every possible one. What they cannot see is left to the reviewer
(review/agent-conduct-rev.md).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import common as c

CODE_EXTENSIONS = set(c.EXTENSIONS)
MAX_FILE_BYTES = 1_000_000

BACKUP_NAME = re.compile(
    r"(\.(bak|old|orig|tmp|swp)$|~$|[-_.](backup|bak|old|copy)(\.[^./]+)?$|\s-\s?copy|\scopy(\.[^./]+)?$|"
    r"\(\s*copy\s*\d*\))",
    re.IGNORECASE,
)
UNFINISHED = re.compile(
    r"(\b(TODO|FIXME|XXX|HACK)\b|NotImplementedException|\btodo!\s*\(|\bunimplemented!\s*\(|"
    r"(?i:\b(throw|panic|raise|Error)\b.*\bnot\s+implemented\b)|(?i:lorem\s+ipsum))"
)
SKIPPED_TEST = re.compile(
    r"(\[Ignore\b|\bSkip\s*=\s*\"|\bt\.Skip(Now|f)?\s*\(|#\[ignore\b|"
    r"\b(it|test|describe|context|suite)\.(skip|only)\s*\(|\b(xit|xtest|xdescribe|fit|fdescribe)\s*\()"
)
DEPRECATION = re.compile(r"(\[Obsolete\b|@deprecated\b|#\[deprecated\b|^\W*(//|/\*|\*)\s*Deprecated:)")
HISTORY_WORDS = {"new", "old", "legacy", "temp", "tmp", "backup", "deprecated", "obsolete", "copy"}
# Declarations of type-level names (types, components, exported functions, database objects). Locals and members
# in lowerCamelCase are left out: "newValue" in an event handler is ordinary code, not development history.
DECLARATION = re.compile(
    r"\b(?:class|interface|struct|enum|record|type|trait|namespace|module|function|fn|def|const|let|var)\s+"
    r"(?P<a>[A-Z]\w*)"
    r"|\bfunc\s+(?:\([^)]*\)\s*)?(?P<b>[A-Z]\w*)"
    r"|(?i:\bCREATE\s+(?:OR\s+ALTER\s+)?(?:TABLE|VIEW|PROCEDURE|PROC|FUNCTION|TRIGGER)\s+)(?P<d>[\w.\[\]]+)"
)


def suppression_problem(line: str) -> str | None:
    """A lint or compiler suppression without the reason AG-27 requires, or a forbidden one."""
    if re.search(r"@ts-(ignore|expect-error|nocheck)\b", line):
        return "TypeScript suppression comment (TS-28 forbids it)"
    if "eslint-disable" in line and not re.search(r"eslint-disable[^*]*?\s--\s*\S", line):
        return "eslint-disable without ' -- reason'"
    if re.search(r"#pragma\s+warning\s+disable", line) and not re.search(r"#pragma\s+warning\s+disable[^/]*//\s*\S", line):
        return "#pragma warning disable without '// reason'"
    if "SuppressMessage(" in line and not re.search(r"Justification\s*=\s*\"[^\"]+\"", line):
        return "SuppressMessage without Justification"
    if re.search(r"#!?\[\s*(allow|expect)\s*\(", line) and not re.search(r"reason\s*=\s*\"[^\"]+\"", line):
        return "#[allow]/#[expect] without reason = \"...\""
    if re.search(r"//\s*nolint", line) and not re.search(r"//\s*nolint\S*\s*//\s*\S", line):
        return "//nolint without '// reason'"
    if re.search(r"--\s*noqa", line, re.IGNORECASE) and not re.search(r"--\s*noqa[^-]*--\s*\S", line, re.IGNORECASE):
        return "-- noqa without '-- reason'"
    return None


def split_words(name: str) -> list[str]:
    name = name.split(".")[-1].strip("[]")
    return [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])\d*|[A-Z][a-z0-9]*|[a-z0-9]+", name)]


def history_word(name: str, is_go_func: bool = False) -> str | None:
    words = split_words(name)
    if len(words) < 2:
        return None
    for index, word in enumerate(words):
        if word == "new" and index == 0 and is_go_func:
            continue  # Go constructors are named NewXxx by convention.
        if word in HISTORY_WORDS or re.fullmatch(r"v\d+", word):
            return word
    return None


def added_lines(root: Path, files: list[Path], timeout: int) -> dict[Path, list[str]]:
    """Lines each file adds compared with HEAD; every line for new files or a repository without commits."""
    added: dict[Path, list[str]] = {}
    tracked_changes: dict[Path, list[str]] = {}
    code, out = c.run(["git", "diff", "HEAD", "--no-color", "--unified=0", "--no-ext-diff"], root, timeout)
    has_head = code == 0
    current = None
    if has_head:
        for line in out.splitlines():
            if line.startswith("+++ "):
                name = line[4:]
                current = (root / name[2:]).resolve() if name.startswith("b/") else None
                if current is not None:
                    tracked_changes.setdefault(current, [])
            elif line.startswith("+") and current is not None:
                tracked_changes[current].append(line[1:])
    for file in files:
        if has_head and file in tracked_changes:
            added[file] = tracked_changes[file]
            continue
        try:
            if file.stat().st_size > MAX_FILE_BYTES:
                continue
            data = file.read_bytes()
        except OSError:
            continue
        if b"\0" in data:
            continue
        added[file] = data.decode("utf-8", errors="replace").splitlines()
    return added


def is_new_file(root: Path, file: Path, timeout: int) -> bool:
    rel = c.relative(file, root)
    code, _ = c.run(["git", "cat-file", "-e", f"HEAD:{rel}"], root, timeout)
    return code != 0


def history_patterns(config: dict) -> tuple[list[re.Pattern], list[str]]:
    """Compiled `allowedHistoryPatterns`, and one error per pattern that is not a valid regular expression."""
    patterns: list[re.Pattern] = []
    errors: list[str] = []
    for pattern in config.get("allowedHistoryPatterns") or []:
        try:
            patterns.append(re.compile(pattern))
        except (re.error, TypeError) as error:
            errors.append(f"allowedHistoryPatterns: '{pattern}' is not a valid regular expression ({error})")
    return patterns, errors


def check(root: Path, files: list[Path], config: dict, timeout: int) -> tuple[list[str], list[str]]:
    """Returns (blocking findings, warnings)."""
    pre_release = config.get("lifecycle") != "released"
    allowed_names = set(config.get("allowedHistoryNames") or [])
    patterns, pattern_errors = history_patterns(config)
    # A broken pattern would silently stop accepting names the human meant to accept: the human must fix it.
    blocking: list[str] = [f"{error} in .claude/nrx3-standards/config.json; ask the human to fix it"
                           for error in pattern_errors]
    warnings: list[str] = []

    def allowed(name: str) -> bool:
        return name in allowed_names or any(p.search(name) for p in patterns)

    def history(finding: str) -> None:
        (blocking if pre_release else warnings).append(finding)

    for file in files:
        rel = c.relative(file, root)
        name = file.name
        if BACKUP_NAME.search(name):
            blocking.append(f"{rel}: backup or temporary file (AG-19)")
        elif is_new_file(root, file, timeout):
            stem = name.split(".")[0]
            word = history_word(stem)
            if word and not allowed(stem):
                history(f"{rel}: file name carries the history word '{word}' (AG-18, AG-19)")

    for file, lines in added_lines(root, files, timeout).items():
        rel = c.relative(file, root)
        is_code = file.suffix.lower() in CODE_EXTENSIONS
        for line in lines:
            snippet = line.strip()[:120]
            if UNFINISHED.search(line):
                blocking.append(f"{rel}: unfinished-work marker (AG-26): {snippet}")
            if not is_code:
                continue
            if SKIPPED_TEST.search(line):
                blocking.append(f"{rel}: skipped or focused test (AG-26): {snippet}")
            problem = suppression_problem(line)
            if problem:
                blocking.append(f"{rel}: {problem} (AG-27): {snippet}")
            if pre_release and DEPRECATION.search(line):
                blocking.append(f"{rel}: deprecation marker in pre-release; remove the old element instead (AG-12): "
                                f"{snippet}")
            for match in DECLARATION.finditer(line):
                declared = match.group("a") or match.group("b") or match.group("d")
                if not declared or allowed(declared):
                    continue
                word = history_word(declared, is_go_func=bool(match.group("b")) and file.suffix == ".go")
                if word:
                    history(f"{rel}: '{declared}' carries the history word '{word}' (AG-18, AG-19; accepted names "
                            f"go in allowedHistoryNames or allowedHistoryPatterns)")
    return blocking, warnings
