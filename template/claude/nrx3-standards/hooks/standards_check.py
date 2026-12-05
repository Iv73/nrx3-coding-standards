"""NRX3 standards, Stop hook: run the language checks on the files changed in the working tree.

Changed files come from git (modified, staged and untracked). For each language the project enables, the matching
tools run on those files only (or on their package or crate when the tool works per package). Red means Claude may
not stop yet: the hook blocks with the tool output (exit code 2, output on stderr). After `maxStopBlocks` blocks in a
row the hook lets Claude stop and tells the user what is still red (NRX3 hook H6 behaviour).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import common as c


def changed_files(root: Path, timeout: int) -> list[Path] | None:
    code, out = c.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], root, timeout)
    if code != 0:
        return None
    files = []
    entries = out.split("\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        status, name = entry[:2], entry[3:]
        if status[0] in "RC":  # renamed or copied: the next entry is the old name
            i += 1
        if "D" in status:
            continue
        path = (root / name).resolve()
        if path.is_file():
            files.append(path)
    return files


def group_by(files: list[Path], root: Path, marker) -> dict[Path, list[Path]]:
    groups: dict[Path, list[Path]] = {}
    for file in files:
        base = c.find_up(file, root, marker)
        if base is not None:
            groups.setdefault(base, []).append(file)
    return groups


def rel(files: list[Path], base: Path) -> list[str]:
    return [f.relative_to(base).as_posix() for f in files]


class Report:
    def __init__(self, event: dict, config: dict):
        self.event = event
        self.config = config
        self.failures: list[str] = []
        self.notes: list[str] = []

    def missing(self, tool: str, what: str) -> None:
        message = f"{what}: {tool} not found, check skipped."
        if self.config.get("missingTool") == "block":
            self.failures.append(message + " (config missingTool=block)")
        elif c.notice_once(self.event, "check-" + tool):
            self.notes.append(message)

    def result(self, title: str, code: int, output: str) -> None:
        if code != 0:
            self.failures.append(f"### {title} (exit {code})\n{c.trim(output)}")


def check_csharp(files, root, timeout, report):
    tool = c.which("dotnet")
    if not tool:
        return report.missing("dotnet", "C# standards")
    projects = group_by(files, root, lambda d: any(d.glob("*.csproj")))
    for base, group in projects.items():
        project = sorted(base.glob("*.csproj"))[0]
        cmd = [tool, "format", str(project), "--verify-no-changes", "--include", *rel(group, base)]
        report.result(f"dotnet format --verify-no-changes ({project.name})", *c.run(cmd, base, timeout))


def check_go(files, root, timeout, report):
    gofmt, go = c.which("gofmt"), c.which("go")
    if not gofmt:
        report.missing("gofmt", "Go formatting")
    else:
        code, out = c.run([gofmt, "-l", *map(str, files)], root, timeout)
        if code != 0 or out.strip():
            report.failures.append("### gofmt -l (files not formatted)\n" + c.trim(out))
    if not go:
        return report.missing("go", "go vet")
    for module, group in group_by(files, root, lambda d: (d / "go.mod").exists()).items():
        packages = sorted({"./" + (f.parent.relative_to(module).as_posix() or ".") for f in group})
        packages = [p if p != "./." else "." for p in packages]
        report.result(f"go vet ({module.name})", *c.run([go, "vet", *packages], module, timeout))


def check_rust(files, root, timeout, report):
    cargo = c.which("cargo")
    if not cargo:
        return report.missing("cargo", "Rust standards")
    for crate in group_by(files, root, lambda d: (d / "Cargo.toml").exists()):
        manifest = str(crate / "Cargo.toml")
        report.result(f"cargo fmt --check ({crate.name})",
                      *c.run([cargo, "fmt", "--manifest-path", manifest, "--check"], crate, timeout))
        report.result(f"cargo clippy -D warnings ({crate.name})",
                      *c.run([cargo, "clippy", "--manifest-path", manifest, "--all-targets", "--", "-D", "warnings"],
                             crate, timeout))


def eslint_major(eslint: str, cwd: Path, timeout: int) -> int:
    code, out = c.run([eslint, "--version"], cwd, timeout)
    match = re.search(r"(\d+)\.", out)
    return int(match.group(1)) if code == 0 and match else 0


def check_ts_js(files, root, timeout, config, report):
    def has_node_tools(d: Path) -> bool:
        return (d / "package.json").exists() and (d / "node_modules").is_dir()

    packages = group_by(files, root, has_node_tools)
    if not packages:
        report.missing("node_modules (eslint)", "TS/JS standards: run your package install first")
        return
    for base, group in packages.items():
        eslint = c.node_bin(base, "eslint")
        if eslint:
            cmd = [eslint]
            if eslint_major(eslint, base, timeout) >= 9:
                cmd.append("--no-warn-ignored")
            report.result(f"eslint ({base.name})", *c.run(cmd + rel(group, base), base, timeout))
        else:
            report.missing("eslint", f"TS/JS lint in {base.name}")
        prettier = c.node_bin(base, "prettier")
        if prettier:
            report.result(f"prettier --check ({base.name})",
                          *c.run([prettier, "--check", "--log-level", "warn", *rel(group, base)], base, timeout))
        tsc = c.node_bin(base, "tsc")
        if config.get("typeCheck") and tsc and (base / "tsconfig.json").exists():
            report.result(f"tsc --noEmit ({base.name})", *c.run([tsc, "--noEmit", "-p", "tsconfig.json"], base, timeout))


def check_sql(files, root, timeout, config, report):
    tool = c.which("sqlfluff")
    if not tool:
        return report.missing("sqlfluff", "SQL standards")
    has_config = (root / ".sqlfluff").exists()
    cmd = [tool, "lint", *rel(files, root)] + ([] if has_config else ["--dialect", config.get("sqlDialect", "tsql")])
    report.result("sqlfluff lint", *c.run(cmd, root, timeout))


def blocks_path(event: dict) -> Path:
    return c.state_dir(event) / "stop-blocks"


def main(event: dict) -> int:
    config = c.load_config()
    root = c.project_dir(event)
    timeout = int(config.get("commandTimeoutSeconds", 300))

    counter = blocks_path(event)
    blocks = int(counter.read_text()) if counter.exists() and event.get("stop_hook_active") else 0

    files = changed_files(root, timeout)
    if files is None:
        if c.notice_once(event, "no-git"):
            c.emit({"systemMessage": "NRX3 standards: not a git repository, standards checks skipped."})
        return 0

    by_lang: dict[str, list[Path]] = {}
    for file in files:
        if c.is_excluded(file, root, config):
            continue
        lang = c.language_of(file, config)
        if lang:
            by_lang.setdefault(lang, []).append(file)

    report = Report(event, config)
    if "csharp" in by_lang:
        check_csharp(by_lang["csharp"], root, timeout, report)
    if "go" in by_lang:
        check_go(by_lang["go"], root, timeout, report)
    if "rust" in by_lang:
        check_rust(by_lang["rust"], root, timeout, report)
    if "ts-js" in by_lang:
        check_ts_js(by_lang["ts-js"], root, timeout, config, report)
    if "sql" in by_lang:
        check_sql(by_lang["sql"], root, timeout, config, report)

    if not report.failures:
        counter.unlink(missing_ok=True)
        if report.notes:
            c.emit({"systemMessage": "NRX3 standards: " + " ".join(report.notes)})
        return 0

    details = c.trim("\n\n".join(report.failures), c.MAX_TOTAL_OUTPUT)
    max_blocks = int(config.get("maxStopBlocks", 3))
    if blocks >= max_blocks:
        counter.unlink(missing_ok=True)
        c.emit({"systemMessage": f"NRX3 standards: checks still red after {blocks} attempts. Tell the user exactly "
                                 f"what remains:\n{details}"})
        return 0

    counter.write_text(str(blocks + 1))
    print("NRX3 standards: the checks below failed on the files you changed. Fix them (rule IDs are in "
          ".claude/rules/nrx3-standards/), then finish. Do not disable a rule to get green without a written "
          f"reason. Attempt {blocks + 1} of {max_blocks}.\n\n{details}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    EVENT = c.read_event()
    try:
        sys.exit(main(EVENT))
    except Exception as error:
        # A crash must not pass silently: block once with the reason, then let Claude stop and tell the user.
        message = f"NRX3 standards check hook crashed: {error}. The standards were not verified."
        if EVENT.get("stop_hook_active"):
            c.emit({"systemMessage": message})
            sys.exit(0)
        print(message + " Tell the user.", file=sys.stderr)
        sys.exit(2)
