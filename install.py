#!/usr/bin/env python3
"""Install or update the NRX3 coding standards kit in a project.

    python install.py --target <project folder> --lifecycle pre-release --langs csharp,angular,sql
    python install.py --target <project folder> --lifecycle released --langs react --web-dir frontend
    python install.py --target <project folder> --lifecycle released          (agent conduct only, no language)

--lifecycle is required: pre-release before the first delivery, released after (agent-conduct.md, AG-10).
Languages: csharp, go, rust, ts-js, angular, react, tsql, postgresql (angular and react include ts-js; one SQL
dialect per project: tsql for SQL Server, postgresql for PostgreSQL).

What it does, and never more:
- copies the kit's files into <project>/.claude/ (rules, skill, agent, review checklists, hooks); re-running updates
  them, since they belong to the kit;
- writes <project>/.claude/nrx3-standards/config.json with the lifecycle and languages given here, and keeps every
  other project parameter when the file already exists;
- adds the four hooks to <project>/.claude/settings.json, after saving a backup, unless they are already there;
- adds one line to <project>/.gitattributes so the hook launcher keeps LF line endings, and two lines to
  <project>/.gitignore (personal settings, settings backups);
- copies a tool configuration (.editorconfig, eslint.config.mjs, .prettierrc.json, rustfmt.toml, .sqlfluff) only when
  the project has none of that kind.
It never deletes a file. Use --dry-run to see what it would do.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

KIT = Path(__file__).resolve().parent
TEMPLATE = KIT / "template" / "claude"  # installed as <project>/.claude
TOOL_CONFIGS = KIT / "tool-configs"

ALL_LANGS = ["csharp", "go", "rust", "ts-js", "angular", "react", "tsql", "postgresql"]
SQL_DIALECTS = {"tsql": "tsql", "postgresql": "postgres"}  # kit language -> SQLFluff dialect
EXTENSIONS = {
    "csharp": ["cs"],
    "go": ["go"],
    "rust": ["rs"],
    "ts-js": ["ts", "tsx", "mts", "cts", "js", "jsx", "mjs", "cjs"],
    "tsql": ["sql"],
    "postgresql": ["sql"],
}
HOOK_MARKER = "nrx3-standards/hooks/launch.sh"

# Tool configuration: (language, template file, file name in the project, names that mean "already configured").
TOOL_FILES = [
    ("csharp", "csharp/.editorconfig", ".editorconfig", [".editorconfig"]),
    ("rust", "rust/rustfmt.toml", "rustfmt.toml", ["rustfmt.toml", ".rustfmt.toml"]),
    ("tsql", "tsql/.sqlfluff", ".sqlfluff", [".sqlfluff", "setup.cfg", "tox.ini", "pyproject.toml"]),
    ("postgresql", "postgresql/.sqlfluff", ".sqlfluff", [".sqlfluff", "setup.cfg", "tox.ini", "pyproject.toml"]),
]
ESLINT_NAMES = ["eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts",
                "eslint.config.mts", "eslint.config.cts", ".eslintrc", ".eslintrc.js", ".eslintrc.cjs",
                ".eslintrc.json", ".eslintrc.yml", ".eslintrc.yaml"]
PRETTIER_NAMES = [".prettierrc", ".prettierrc.json", ".prettierrc.yml", ".prettierrc.yaml", ".prettierrc.json5",
                  ".prettierrc.js", ".prettierrc.mjs", ".prettierrc.cjs", ".prettierrc.toml", "prettier.config.js",
                  "prettier.config.mjs", "prettier.config.cjs", "prettier.config.ts"]


class Installer:
    def __init__(self, target: Path, dry_run: bool):
        self.target = target
        self.dry_run = dry_run
        self.log: list[str] = []

    def write(self, dest: Path, content: str | bytes, note: str) -> None:
        verb = "update" if dest.exists() else "create"
        self.log.append(f"{verb:7} {dest.relative_to(self.target).as_posix()}  {note}".rstrip())
        if self.dry_run:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            dest.write_bytes(content)
        else:
            dest.write_text(content, encoding="utf-8", newline="\n")

    def copy(self, src: Path, dest: Path, note: str = "") -> None:
        self.write(dest, src.read_bytes(), note)

    def skip(self, path: str, reason: str) -> None:
        self.log.append(f"keep    {path}  ({reason})")


def parse_langs(raw: str) -> list[str]:
    langs = [l.strip().lower() for l in (raw or "").split(",") if l.strip()]
    unknown = [l for l in langs if l not in ALL_LANGS]
    if unknown:
        sys.exit(f"Unknown language(s): {', '.join(unknown)}. Choose from: {', '.join(ALL_LANGS)}")
    if {"tsql", "postgresql"} <= set(langs):
        sys.exit("Choose one SQL dialect per project: tsql or postgresql. Both rule files apply to every .sql file.")
    if {"angular", "react"} & set(langs) and "ts-js" not in langs:
        langs.append("ts-js")
    return [l for l in ALL_LANGS if l in langs]


def set_paths(markdown: str, patterns: list[str]) -> str:
    block = "paths:\n" + "".join(f'  - "{p}"\n' for p in patterns)
    return re.sub(r"paths:\n(?:  - .*\n)+", lambda _: block, markdown, count=1)


def install_kit_files(inst: Installer, langs: list[str], angular_paths: list[str]) -> None:
    rules_src = TEMPLATE / "rules" / "nrx3-standards"
    rules_dst = inst.target / ".claude" / "rules" / "nrx3-standards"
    review_src = TEMPLATE / "nrx3-standards" / "review"
    review_dst = inst.target / ".claude" / "nrx3-standards" / "review"

    inst.copy(rules_src / "agent-conduct.md", rules_dst / "agent-conduct.md", "(level 0, always loaded)")
    inst.copy(review_src / "agent-conduct-rev.md", review_dst / "agent-conduct-rev.md")
    inst.copy(review_src / "architecture-rev.md", review_dst / "architecture-rev.md")

    exts = sorted({e for l in langs for e in EXTENSIONS.get(l, [])})
    if exts:
        quality = (rules_src / "code-quality.md").read_text(encoding="utf-8")
        pattern = "**/*.{" + ",".join(exts) + "}" if len(exts) > 1 else "**/*." + exts[0]
        inst.write(rules_dst / "code-quality.md", set_paths(quality, [pattern]), "(level 1)")
        inst.copy(review_src / "code-quality-rev.md", review_dst / "code-quality-rev.md")

    for lang in langs:
        dev = (rules_src / f"{lang}-dev.md").read_text(encoding="utf-8")
        if lang == "angular" and angular_paths:
            dev = set_paths(dev, angular_paths)
        inst.write(rules_dst / f"{lang}-dev.md", dev, "(level 2)")
        inst.copy(review_src / f"{lang}-rev.md", review_dst / f"{lang}-rev.md")

    skill = TEMPLATE / "skills" / "architecture-design" / "SKILL.md"
    inst.copy(skill, inst.target / ".claude" / "skills" / "architecture-design" / "SKILL.md", "(level 3)")
    inst.copy(TEMPLATE / "agents" / "standards-reviewer.md",
              inst.target / ".claude" / "agents" / "standards-reviewer.md", "(reviewer)")

    kit_dst = inst.target / ".claude" / "nrx3-standards"
    for name in ["SOURCES.md", "VERSION"]:
        inst.copy(TEMPLATE / "nrx3-standards" / name, kit_dst / name)
    for hook in sorted((TEMPLATE / "nrx3-standards" / "hooks").iterdir()):
        if hook.is_file() and hook.suffix in {".py", ".sh"}:
            inst.copy(hook, kit_dst / "hooks" / hook.name)


def install_config(inst: Installer, langs: list[str], lifecycle: str) -> None:
    dest = inst.target / ".claude" / "nrx3-standards" / "config.json"
    config = json.loads((TEMPLATE / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    if dest.exists():
        try:
            config.update(json.loads(dest.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            sys.exit(f"{dest} is not valid JSON: fix or remove it, then run again.")
    config["programmingLanguages"] = langs
    config["lifecycle"] = lifecycle
    for lang, dialect in SQL_DIALECTS.items():
        if lang in langs:
            config["sqlDialect"] = dialect
    note = f"(lifecycle: {lifecycle}; languages: {', '.join(langs) or 'none'})"
    inst.write(dest, json.dumps(config, indent=2) + "\n", note)


def install_hooks(inst: Installer) -> None:
    dest = inst.target / ".claude" / "settings.json"
    snippet = json.loads((TEMPLATE / "nrx3-standards" / "settings.hooks.json").read_text(encoding="utf-8"))
    settings: dict = {}
    if dest.exists():
        try:
            settings = json.loads(dest.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            sys.exit(f"{dest} is not valid JSON: the hooks were not added. Fix it, then run again.")
    hooks = settings.setdefault("hooks", {})
    added = []
    for event, groups in snippet["hooks"].items():
        existing = json.dumps(hooks.get(event, []))
        if HOOK_MARKER in existing:
            continue
        hooks.setdefault(event, []).extend(groups)
        added.append(event)
    if not added:
        inst.skip(".claude/settings.json", "NRX3 hooks already present")
        return
    if dest.exists() and not inst.dry_run:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(dest, dest.with_name(f"settings.json.bak-{stamp}"))
        inst.log.append(f"backup  .claude/settings.json.bak-{stamp}")
    inst.write(dest, json.dumps(settings, indent=2) + "\n", "(hooks: " + ", ".join(added) + ")")


GITATTRIBUTES_LINE = ".claude/nrx3-standards/hooks/*.sh text eol=lf"


GITIGNORE_LINES = [".claude/settings.local.json", ".claude/settings.json.bak-*"]


def install_gitignore(inst: Installer) -> None:
    """Personal settings and the installer's own settings backups stay out of Git and out of the stop checks."""
    dest = inst.target / ".gitignore"
    current = dest.read_text(encoding="utf-8") if dest.exists() else ""
    missing = [line for line in GITIGNORE_LINES if line not in current.splitlines()]
    if not missing:
        inst.skip(".gitignore", "NRX3 lines already present")
        return
    content = current + ("" if current.endswith("\n") or not current else "\n") + \
        "# NRX3 standards: personal Claude Code settings and settings backups made by the installer\n" + \
        "\n".join(missing) + "\n"
    inst.write(dest, content, "(personal settings, settings backups)")


def install_gitattributes(inst: Installer) -> None:
    """Keep the hook launcher in LF: Git Bash cannot run a script with CRLF line endings."""
    dest = inst.target / ".gitattributes"
    current = dest.read_text(encoding="utf-8") if dest.exists() else ""
    if GITATTRIBUTES_LINE in current:
        inst.skip(".gitattributes", "LF rule for the hook launcher already present")
        return
    content = current + ("" if current.endswith("\n") or not current else "\n") + \
        "# NRX3 standards: Git Bash needs LF line endings in the hook launcher.\n" + GITATTRIBUTES_LINE + "\n"
    inst.write(dest, content, "(LF for the hook launcher)")


def install_tool_configs(inst: Installer, langs: list[str], web_dir: Path) -> None:
    for lang, src, name, markers in TOOL_FILES:
        if lang not in langs:
            continue
        found = [m for m in markers if (inst.target / m).exists()]
        if found and (lang not in SQL_DIALECTS or ".sqlfluff" in found or _sqlfluff_in(inst.target, found)):
            inst.skip(name, f"project already has {found[0]}; compare with tool-configs/{src}")
        else:
            inst.copy(TOOL_CONFIGS / src, inst.target / name, "(tool config)")

    if {"ts-js", "angular", "react"} & set(langs):
        rel_web = web_dir.relative_to(inst.target).as_posix() if web_dir != inst.target else "."
        eslint_found = [n for n in ESLINT_NAMES if (web_dir / n).exists()]
        if eslint_found:
            inst.skip(f"{rel_web}/{eslint_found[0]}", "ESLint already configured; compare with tool-configs/")
        elif "angular" in langs:
            inst.skip(f"{rel_web}/eslint.config.js", "Angular: run `ng add angular-eslint` (see README)")
        else:
            src = "react/eslint.config.mjs" if "react" in langs else "ts-js/eslint.config.mjs"
            inst.copy(TOOL_CONFIGS / src, web_dir / "eslint.config.mjs", "(tool config)")
        prettier_found = [n for n in PRETTIER_NAMES if (web_dir / n).exists()]
        if prettier_found:
            inst.skip(f"{rel_web}/{prettier_found[0]}", "Prettier already configured")
        else:
            inst.copy(TOOL_CONFIGS / "prettier" / ".prettierrc.json", web_dir / ".prettierrc.json", "(tool config)")


def _sqlfluff_in(target: Path, found: list[str]) -> bool:
    for name in found:
        text = (target / name).read_text(encoding="utf-8", errors="replace")
        if "[sqlfluff" in text or "[tool.sqlfluff" in text:
            return True
    return False


NEXT_STEPS = {
    "csharp": "C#: .NET SDK on PATH (dotnet format ships with it).",
    "go": "Go: Go toolchain on PATH (gofmt, go vet).",
    "rust": "Rust: rustup components rustfmt and clippy (rustup component add rustfmt clippy).",
    "ts-js": "TS/JS: npm install --save-dev eslint @eslint/js typescript typescript-eslint prettier",
    "angular": "Angular: ng add angular-eslint, then add the NRX3 rules block (tool-configs/ts-js/eslint.config.mjs).",
    "react": "React: npm install --save-dev eslint-plugin-react-hooks",
    "tsql": "SQL Server: pip install sqlfluff",
    "postgresql": "PostgreSQL: pip install sqlfluff",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Install the NRX3 coding standards kit in a project.")
    parser.add_argument("--target", required=True, help="project root folder")
    parser.add_argument("--lifecycle", required=True, choices=["pre-release", "released"],
                        help="pre-release before the first delivery, released after (a human decision)")
    parser.add_argument("--langs", default="", help="comma-separated, optional: " + ",".join(ALL_LANGS))
    parser.add_argument("--angular-paths", default="src/**/*.ts,src/**/*.html",
                        help="globs for Angular files, relative to the project root (default: %(default)s)")
    parser.add_argument("--web-dir", default=".", help="folder of the web app's package.json, relative to target")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.is_dir():
        sys.exit(f"Target folder not found: {target}")
    web_dir = (target / args.web_dir).resolve()
    if not web_dir.is_dir():
        sys.exit(f"--web-dir not found: {web_dir}")
    langs = parse_langs(args.langs)
    angular_paths = [p.strip() for p in args.angular_paths.split(",") if p.strip()]

    inst = Installer(target, args.dry_run)
    install_kit_files(inst, langs, angular_paths)
    install_config(inst, langs, args.lifecycle)
    install_hooks(inst)
    install_gitignore(inst)
    install_gitattributes(inst)
    install_tool_configs(inst, langs, web_dir)

    print(("DRY RUN, nothing written. " if args.dry_run else "") + f"NRX3 standards kit -> {target}")
    print("\n".join("  " + line for line in inst.log))
    if langs:
        print("\nTools the hooks use (missing tools are reported, not installed):")
        for lang in langs:
            print("  - " + NEXT_STEPS[lang])
    print("\nNext: set the project parameters in .claude/nrx3-standards/config.json (humanLanguages, workingDocs,"
          " verifyCommands), or let Claude ask you for them at the first session. Then commit .claude/ and the tool"
          " configs, and run the hook tests in the README on this machine.")


if __name__ == "__main__":
    main()
