#!/usr/bin/env python3
"""Tests for the NRX3 standards kit: installer and hooks (session, guard, format, check).

    python tests/run_tests.py            # all languages whose tools are installed on this machine
    python tests/run_tests.py --keep     # keep the scratch project to inspect it

Each test feeds the hook the JSON event Claude Code would send, through the real launcher (bash launch.sh), and checks
the exit code and output. A language whose tools are missing is reported as SKIP, not as a pass. Run it on the
machine where the agents run (NRX3 method 1.4: test the hooks on the real machine).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import uuid
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RESULTS: list[tuple[str, str, str]] = []


def record(status: str, name: str, detail: str = "") -> None:
    RESULTS.append((status, name, detail))
    print(f"{status:4} {name}" + (f"  -- {detail}" if detail else ""), flush=True)


def sh(cmd: list[str], cwd: Path, stdin: str = "", env: dict | None = None, timeout: int = 900):
    # On Windows, CreateProcess finds only .exe files: npm and npx are .cmd scripts that shutil.which resolves.
    cmd = [shutil.which(cmd[0]) or cmd[0], *cmd[1:]]
    proc = subprocess.run(cmd, cwd=str(cwd), input=stdin.encode(), capture_output=True, env=env, timeout=timeout)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # LF on every platform: write_text would turn \n into CRLF on Windows, which gofmt reports as unformatted.
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(textwrap.dedent(text).lstrip("\n"))
    return path


def bash_exe() -> str:
    """Git Bash on Windows (what Claude Code uses for hooks), plain bash elsewhere.

    On Windows, the "bash" found on PATH can be WSL's bash.exe, which is not what Claude Code runs.
    """
    if os.name != "nt":
        return "bash"
    candidates = [os.environ.get("CLAUDE_CODE_GIT_BASH_PATH", ""),
                  r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files (x86)\Git\bin\bash.exe"]
    git = shutil.which("git")
    if git:
        candidates.append(str(Path(git).resolve().parent.parent / "bin" / "bash.exe"))
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    sys.exit("Git Bash not found. Install Git for Windows or set CLAUDE_CODE_GIT_BASH_PATH.")


BASH = bash_exe()


class Project:
    def __init__(self, root: Path, env: dict):
        self.root = root
        self.env = env
        self.launcher = root / ".claude" / "nrx3-standards" / "hooks" / "launch.sh"

    def hook(self, mode: str, event: dict):
        env = dict(self.env, CLAUDE_PROJECT_DIR=str(self.root))
        return sh([BASH, str(self.launcher), mode], self.root, json.dumps(event), env)

    def format(self, file: Path, session: str):
        return self.hook("format", {"session_id": session, "hook_event_name": "PostToolUse", "tool_name": "Edit",
                                    "tool_input": {"file_path": str(file)}})

    def check(self, session: str, active: bool = False, last_message: str = ""):
        return self.hook("check", {"session_id": session, "hook_event_name": "Stop", "stop_hook_active": active,
                                   "last_assistant_message": last_message})

    def session_start(self, source: str = "startup"):
        return self.hook("session", {"session_id": session(), "hook_event_name": "SessionStart", "source": source})

    def guard(self, tool: str, tool_input: dict):
        return self.hook("guard", {"session_id": session(), "hook_event_name": "PreToolUse", "tool_name": tool,
                                   "tool_input": tool_input})

    @property
    def config_path(self) -> Path:
        return self.root / ".claude" / "nrx3-standards" / "config.json"

    def set_config(self, **values) -> None:
        config = json.loads(self.config_path.read_text(encoding="utf-8"))
        config.update(values)
        self.config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

    def git_reset(self) -> None:
        sh(["git", "add", "-A"], self.root, env=self.env)
        sh(["git", "commit", "-q", "-m", "baseline", "--allow-empty"], self.root, env=self.env)


def session() -> str:
    return "test-" + uuid.uuid4().hex[:8]


def expect(name: str, ok: bool, detail: str = "") -> None:
    record("PASS" if ok else "FAIL", name, "" if ok else detail[:600])


def test_installer(tmp: Path, env: dict) -> Project:
    root = tmp / "project"
    root.mkdir()
    sh(["git", "init", "-q"], root, env=env)
    sh(["git", "config", "user.email", "test@example.com"], root, env=env)
    sh(["git", "config", "user.name", "test"], root, env=env)
    write(root / ".claude" / "settings.json", '{"permissions": {"deny": ["Read(./.env)"]}}')

    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root),
                         "--lifecycle", "pre-release", "--langs", "csharp,go,rust,react,tsql"], KIT, env=env)
    expect("installer runs", code == 0, out + err)
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    expect("installer keeps existing settings", settings.get("permissions", {}).get("deny") == ["Read(./.env)"],
           json.dumps(settings))
    expect("installer adds the SessionStart, PreToolUse, PostToolUse and Stop hooks",
           {"SessionStart", "PreToolUse", "PostToolUse", "Stop"} <= set(settings.get("hooks", {})), json.dumps(settings))
    sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "pre-release",
        "--langs", "csharp,go,rust,react,tsql"], KIT, env=env)
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    expect("installer is idempotent (no duplicate hooks)", len(settings["hooks"]["Stop"]) == 1,
           json.dumps(settings["hooks"]))
    rules = root / ".claude" / "rules" / "nrx3-standards"
    expected = {"agent-conduct.md", "code-quality.md", "csharp-dev.md", "go-dev.md", "rust-dev.md", "ts-js-dev.md", "react-dev.md",
                "tsql-dev.md"}
    expect("installer copies only the chosen languages", {p.name for p in rules.glob("*.md")} == expected,
           str(sorted(p.name for p in rules.glob("*.md"))))
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    expect("config lists languages (react adds ts-js)",
           config["programmingLanguages"] == ["csharp", "go", "rust", "ts-js", "react", "tsql"],
           str(config["programmingLanguages"]))
    expect("config records the lifecycle given to the installer", config["lifecycle"] == "pre-release",
           str(config["lifecycle"]))
    gitignore = (root / ".gitignore").read_text(encoding="utf-8") if (root / ".gitignore").exists() else ""
    expect("installer ignores personal settings and settings backups",
           ".claude/settings.local.json" in gitignore and ".claude/settings.json.bak-*" in gitignore, gitignore)
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--langs", "go"], KIT, env=env)
    expect("installer refuses to run without --lifecycle", code != 0 and "lifecycle" in (out + err), out + err)
    bare = tmp / "bare"
    bare.mkdir()
    sh([sys.executable, str(KIT / "install.py"), "--target", str(bare), "--lifecycle", "released"], KIT, env=env)
    bare_rules = {p.name for p in (bare / ".claude" / "rules" / "nrx3-standards").glob("*.md")}
    expect("installer without --langs installs agent conduct only", bare_rules == {"agent-conduct.md"},
           str(sorted(bare_rules)))
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(bare), "--lifecycle", "released",
                         "--langs", "tsql,postgresql"], KIT, env=env)
    expect("installer refuses two SQL dialects in one project", code != 0 and "one SQL dialect" in (out + err),
           out + err)
    for name in [".editorconfig", "rustfmt.toml", ".sqlfluff", "eslint.config.mjs", ".prettierrc.json"]:
        expect(f"installer adds tool config {name}", (root / name).exists())
    return Project(root, env)


def test_go(p: Project) -> None:
    if not (shutil.which("gofmt") and shutil.which("go")):
        return record("SKIP", "go", "gofmt / go not on PATH")
    write(p.root / "go.mod", "module example.com/demo\n\ngo 1.21\n")
    p.git_reset()
    f = write(p.root / "demo.go", 'package demo\nimport "fmt"\nfunc Hello( ) string {\nreturn fmt.Sprint("hi")}\n')
    code, out, _ = p.format(f, session())
    expect("go: format hook runs gofmt", code == 0 and "func Hello() string {" in f.read_text(), f.read_text())
    write(p.root / "demo.go", 'package demo\n\nimport "fmt"\n\n// Hello says hi.\nfunc Hello() string {\n'
                              '\treturn fmt.Sprintf("%d", "hi")\n}\n')
    s = session()
    code, _, err = p.check(s)
    expect("go: stop hook blocks on go vet finding", code == 2 and "go vet" in err, err)
    code, _, err = p.check(s, active=True)
    code, _, err = p.check(s, active=True)
    code, out, err = p.check(s, active=True)
    expect("go: stop hook lets Claude stop after 3 blocks and tells the user",
           code == 0 and "still red" in out, f"code={code} out={out} err={err}")
    write(p.root / "demo.go", 'package demo\n\nimport "fmt"\n\n// Hello says hi.\nfunc Hello() string {\n'
                              '\treturn fmt.Sprintf("%s", "hi")\n}\n')
    code, out, err = p.check(session())
    expect("go: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()


def test_rust(p: Project) -> None:
    if not (shutil.which("cargo") and shutil.which("rustfmt")):
        return record("SKIP", "rust", "cargo / rustfmt not on PATH")
    code, _, _ = sh(["cargo", "clippy", "--version"], p.root, env=p.env)
    if code != 0:
        return record("SKIP", "rust", "clippy not installed (rustup component add clippy)")
    write(p.root / "crate" / "Cargo.toml", '[package]\nname = "demo"\nversion = "0.1.0"\nedition = "2021"\n')
    p.git_reset()
    f = write(p.root / "crate" / "src" / "lib.rs", "pub fn add(a:i32,b:i32)->i32{a+b}\n")
    code, _, _ = p.format(f, session())
    expect("rust: format hook runs rustfmt", "pub fn add(a: i32, b: i32) -> i32 {" in f.read_text(), f.read_text())
    write(p.root / "crate" / "src" / "lib.rs",
          "/// Length.\npub fn len_of(v: &Vec<i32>) -> usize {\n    v.len()\n}\n")
    code, _, err = p.check(session())
    expect("rust: stop hook blocks on clippy warning (ptr_arg)", code == 2 and "clippy" in err, err)
    write(p.root / "crate" / "src" / "lib.rs", "/// Length.\npub fn len_of(v: &[i32]) -> usize {\n    v.len()\n}\n")
    code, out, err = p.check(session())
    expect("rust: stop hook passes on clean code", code == 0, out + err)
    shutil.rmtree(p.root / "crate" / "target", ignore_errors=True)
    p.git_reset()


def test_sql(p: Project) -> None:
    if not shutil.which("sqlfluff", path=p.env.get("PATH")):
        return record("SKIP", "sql", "sqlfluff not on PATH (pip install sqlfluff)")
    f = write(p.root / "db" / "q.sql", "select a+b from dbo.t\n")
    code, _, _ = p.format(f, session())
    expect("sql: format hook runs sqlfluff fix", "a + b" in f.read_text(), f.read_text())
    write(p.root / "db" / "q.sql", "SELECT a FROM dbo.t\nwhere a = 1\n")
    code, _, err = p.check(session())
    expect("sql: stop hook blocks on sqlfluff finding (inconsistent keyword case)", code == 2 and "sqlfluff" in err,
           err)
    write(p.root / "db" / "q.sql", "SELECT a FROM dbo.t\nWHERE a = 1\n")
    code, out, err = p.check(session())
    expect("sql: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()


def test_ts(p: Project) -> None:
    if not shutil.which("npm"):
        return record("SKIP", "ts/react", "npm not on PATH")
    write(p.root / "package.json", '{"name": "demo", "private": true, "type": "module"}\n')
    code, out, err = sh(["npm", "install", "--silent", "--no-audit", "--no-fund", "--save-dev", "eslint", "@eslint/js",
                         "typescript", "typescript-eslint", "eslint-plugin-react-hooks", "prettier"],
                        p.root, env=p.env)
    if code != 0:
        return record("SKIP", "ts/react", "npm install failed: " + (out + err)[-300:])
    write(p.root / ".gitignore", "node_modules/\n")
    p.git_reset()
    f = write(p.root / "src" / "a.ts", 'export const x = "hi"\n')
    p.format(f, session())
    expect("ts: format hook runs prettier (single quotes, semicolon)", f.read_text().strip() == "export const x = 'hi';",
           f.read_text())
    write(p.root / "src" / "a.ts", "export function eq(a: number, b: number): boolean {\n  return a == b;\n}\n")
    code, _, err = p.check(session())
    expect("ts: stop hook blocks on eslint eqeqeq (TS-22)", code == 2 and "eqeqeq" in err, err)
    write(p.root / "src" / "App.tsx", textwrap.dedent("""\
        import { useState } from 'react';

        export function App({ show }: { show: boolean }) {
          if (!show) {
            return null;
          }
          const [n] = useState(0);
          return <p>{n}</p>;
        }
        """))
    write(p.root / "src" / "a.ts", "export function eq(a: number, b: number): boolean {\n  return a === b;\n}\n")
    code, _, err = p.check(session())
    expect("react: stop hook blocks on Rules of Hooks (RX-08)", code == 2 and "rules-of-hooks" in err, err)
    (p.root / "src" / "App.tsx").unlink()
    code, out, err = p.check(session())
    expect("ts: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()


def test_csharp_with_shim(p: Project, tmp: Path) -> None:
    """The .NET SDK may be absent where the kit is tested: a shim records the dotnet commands the hooks build."""
    real = shutil.which("dotnet")
    shim_dir = tmp / "shim"
    shim_dir.mkdir(exist_ok=True)
    log = tmp / "dotnet-calls.txt"
    shim = write(shim_dir / "dotnet", f"""\
        #!/usr/bin/env bash
        echo "$PWD|$*" >> "{log.as_posix()}"
        case "$*" in *--verify-no-changes*) echo "error WHITESPACE: Fix whitespace formatting."; exit 2;; esac
        exit 0
        """)
    shim.chmod(0o755)
    if os.name == "nt":
        return record("SKIP", "csharp (shim)", "shim test runs on Linux/macOS only" +
                      ("; real dotnet found: test on a real project" if real else ""))
    env = dict(p.env, PATH=str(shim_dir) + os.pathsep + p.env["PATH"])
    shim_project = Project(p.root, env)
    write(p.root / "app" / "App.csproj", "<Project Sdk=\"Microsoft.NET.Sdk\"></Project>\n")
    p.git_reset()
    f = write(p.root / "app" / "Program.cs", "namespace App;\n\npublic static class Program { }\n")
    shim_project.format(f, session())
    calls = log.read_text() if log.exists() else ""
    expect("csharp: format hook calls dotnet format whitespace --folder --include <file>",
           "format whitespace" in calls and "--folder --include Program.cs" in calls, calls)
    code, _, err = shim_project.check(session())
    calls = log.read_text()
    expect("csharp: stop hook calls dotnet format <csproj> --verify-no-changes --include <files> and blocks on red",
           code == 2 and "App.csproj --verify-no-changes --include Program.cs" in calls, calls + err)
    (p.root / "app" / "Program.cs").unlink()
    p.git_reset()


def test_missing_tool(p: Project) -> None:
    env = dict(p.env)
    sqlfluff = shutil.which("sqlfluff", path=env.get("PATH"))
    if sqlfluff:
        env["PATH"] = os.pathsep.join(d for d in env["PATH"].split(os.pathsep)
                                      if Path(d).resolve() != Path(sqlfluff).resolve().parent)
    if shutil.which("sqlfluff", path=env["PATH"]):
        return record("SKIP", "missing tool", "could not hide sqlfluff from PATH")
    write(p.root / "db" / "r.sql", "SELECT 1;\n")
    s = session()
    no_tool = Project(p.root, env)
    code, out, err = no_tool.check(s)
    expect("missing tool: warns the user once, does not block", code == 0 and "sqlfluff not found" in out, out + err)
    code, out, err = no_tool.check(s)
    expect("missing tool: no repeat warning in the same session", code == 0 and "sqlfluff" not in out, out + err)
    (p.root / "db" / "r.sql").unlink()


def test_excluded(p: Project) -> None:
    if not shutil.which("gofmt"):
        return record("SKIP", "exclude", "gofmt not on PATH")
    f = write(p.root / "docs" / "vault" / "x.go", "package x\nfunc A( ) {}\n")
    before = f.read_text()
    p.format(f, session())
    expect("exclude: format hook never touches docs/vault/", f.read_text() == before, f.read_text())
    f.unlink()


def test_session(p: Project) -> None:
    code, out, _ = p.session_start()
    expect("session: missing parameters make Claude ask the human first",
           code == 0 and "MISSING PROJECT PARAMETERS" in out and "Lifecycle: pre-release" in out, out)
    p.set_config(humanLanguages={"code": ["en"], "comments": ["en"], "tests": ["en"], "references": ["fr"],
                                 "intent": ["fr"], "technicalDocs": ["fr", "de"], "userDocs": ["fr", "de"],
                                 "humanCommunication": ["fr"], "commits": ["en"], "ui": []},
                 workingDocs={"references": ["docs/references/"], "intent": []})
    code, out, _ = p.session_start("compact")
    expect("session: after a compaction the full context is injected again",
           code == 0 and "MISSING" not in out and "technical documentation: fr, de" in out
           and "session event: compact" in out and "user interface: none" in out, out)


def test_guard(p: Project) -> None:
    def decision(out: str) -> str:
        try:
            return json.loads(out)["hookSpecificOutput"]["permissionDecision"]
        except (ValueError, KeyError):
            return ""
    _, out, _ = p.guard("Edit", {"file_path": str(p.config_path)})
    expect("guard: editing config.json asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Write", {"file_path": str(p.root / ".claude" / "rules" / "nrx3-standards" / "go-dev.md")})
    expect("guard: editing a kit rule asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Write", {"file_path": str(p.root / "src" / "app.ts")})
    expect("guard: ordinary files pass silently", out.strip() == "", out)
    _, out, _ = p.guard("Bash", {"command": "sed -i 's/pre-release/released/' .claude/nrx3-standards/config.json"})
    expect("guard: a shell write to config.json asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Bash", {"command": "cat .claude/nrx3-standards/config.json"})
    expect("guard: reading config.json passes", out.strip() == "", out)


def test_charter_checks(p: Project) -> None:
    p.git_reset()
    cases = [
        ("notes.bak", "kept for later\n", "backup or temporary file"),
        ("docs/plan.md", "# Plan\n\nTODO: write the plan\n", "unfinished-work marker"),
        ("src/skip.test.ts", "it.skip('works', () => {});\n", "skipped or focused test"),
    ]
    if shutil.which("gofmt"):
        cases += [
            ("svc/a.go", "package svc\n\n// F does f.\nfunc F() { _ = 1 //nolint:all\n}\n", "//nolint without"),
            ("svc/b.go", "package svc\n\n// UserServiceV2 serves users.\ntype UserServiceV2 struct{}\n",
             "history word 'v2'"),
        ]
    for name, content, expected in cases:
        f = write(p.root / name, content)
        code, _, err = p.check(session())
        expect(f"charter: {expected} blocks ({name})", code == 2 and expected in err, err)
        f.unlink()
    if shutil.which("gofmt"):
        write(p.root / "svc" / "c.go", "package svc\n\n// Server serves.\ntype Server struct{}\n\n"
                                        "// NewServer builds a Server.\nfunc NewServer() *Server { return &Server{} }\n")
        code, out, err = p.check(session())
        expect("charter: Go constructor NewXxx is not a history name", code == 0, out + err)
        (p.root / "svc" / "c.go").unlink()
        f = write(p.root / "svc" / "b.go", "package svc\n\n// UserServiceV2 serves users.\ntype UserServiceV2 struct{}\n")
        p.set_config(lifecycle="released")
        code, out, err = p.check(session())
        expect("charter: history name only warns once released", code == 0 and "UserServiceV2" in out, out + err)
        p.set_config(lifecycle="pre-release", allowedHistoryNames=["UserServiceV2"])
        code, out, err = p.check(session())
        expect("charter: a name in allowedHistoryNames passes", code == 0, out + err)
        p.set_config(allowedHistoryNames=[])
        f.unlink()
    pattern_file = write(p.root / "src" / "accounts.ts",
                         "export interface NewAccountBody {\n  email: string;\n}\n\n"
                         "export class MembersBackupTile {}\n")
    p.set_config(lifecycle="pre-release", allowedHistoryPatterns=["^New[A-Z]", "Backup"])
    code, out, err = p.check(session())
    expect("charter: names matching allowedHistoryPatterns pass", "history word" not in err, out + err)
    p.set_config(allowedHistoryPatterns=["^New[A-Z]"])
    code, _, err = p.check(session())
    expect("charter: allowedHistoryPatterns accepts only the names it matches",
           code == 2 and "MembersBackupTile" in err and "NewAccountBody" not in err, err)
    p.set_config(allowedHistoryPatterns=["(unclosed"])
    code, _, err = p.check(session())
    expect("charter: an invalid allowedHistoryPatterns entry blocks with its error",
           code == 2 and "'(unclosed' is not a valid regular expression" in err, err)
    p.set_config(allowedHistoryPatterns=[])
    pattern_file.unlink()
    write(p.root / "docs" / "ok.md", "# Notes\n")
    p.set_config(verifyCommands=[{"name": "failing build", "command": "exit 3"}])
    code, _, err = p.check(session())
    expect("verify: a failing build or test command blocks", code == 2 and "verify: failing build" in err, err)
    p.set_config(verifyCommands=[{"name": "passing build", "command": "exit 0"}])
    code, out, err = p.check(session())
    expect("verify: passing commands let Claude stop", code == 0, out + err)
    p.set_config(verifyCommands=[])
    s = session()
    p.format(p.root / "docs" / "ok.md", s)
    code, _, err = p.check(s, last_message="Done, I updated the notes.")
    expect("report: changed files without a Definition of Done block (AG-35)", code == 2 and "AG-35" in err, err)
    code, out, err = p.check(s, last_message="## Definition of Done\n- Requirements fully met: done")
    expect("report: a Definition of Done lets Claude stop", code == 0, out + err)
    (p.root / "docs" / "ok.md").unlink()
    p.git_reset()


def test_postgresql(tmp: Path, env: dict) -> None:
    root = tmp / "pg-project"
    root.mkdir()
    for cmd in (["git", "init", "-q"], ["git", "config", "user.email", "test@example.com"],
                ["git", "config", "user.name", "test"]):
        sh(cmd, root, env=env)
    sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "pre-release",
        "--langs", "postgresql"], KIT, env=env)
    rules = {p.name for p in (root / ".claude" / "rules" / "nrx3-standards").glob("*.md")}
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    sqlfluff_cfg = (root / ".sqlfluff").read_text(encoding="utf-8") if (root / ".sqlfluff").exists() else ""
    expect("postgresql: installer copies postgresql-dev.md, not tsql-dev.md",
           "postgresql-dev.md" in rules and "tsql-dev.md" not in rules, str(sorted(rules)))
    expect("postgresql: dialect postgres in config and .sqlfluff",
           config.get("sqlDialect") == "postgres" and "dialect = postgres" in sqlfluff_cfg, sqlfluff_cfg)
    if not shutil.which("sqlfluff", path=env.get("PATH")):
        return record("SKIP", "postgresql lint", "sqlfluff not on PATH (pip install sqlfluff)")
    p = Project(root, env)
    p.git_reset()
    write(root / "db" / "q.sql", "SELECT now()::date AS today, id FROM app.orders\nwhere id > 0;\n")
    code, _, err = p.check(session())
    expect("postgresql: stop hook blocks on sqlfluff finding (postgres dialect)", code == 2 and "sqlfluff" in err, err)
    write(root / "db" / "q.sql", "SELECT\n    id,\n    now()::date AS today\nFROM app.orders\nWHERE id > 0;\n")
    code, out, err = p.check(session())
    expect("postgresql: PostgreSQL-only syntax (::) passes with the postgres dialect", code == 0, out + err)


def main() -> None:
    keep = "--keep" in sys.argv
    tmp = Path(tempfile.mkdtemp(prefix="nrx3-kit-test-"))
    env = dict(os.environ)
    try:
        project = test_installer(tmp, env)
        project.git_reset()
        test_session(project)
        test_guard(project)
        test_charter_checks(project)
        test_excluded(project)
        test_go(project)
        test_rust(project)
        test_sql(project)
        test_ts(project)
        test_csharp_with_shim(project, tmp)
        test_missing_tool(project)
        test_postgresql(tmp, env)
    finally:
        if keep:
            print(f"\nScratch project kept: {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    counts = {s: sum(1 for r in RESULTS if r[0] == s) for s in ("PASS", "FAIL", "SKIP")}
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped")
    sys.exit(1 if counts["FAIL"] else 0)


if __name__ == "__main__":
    main()
