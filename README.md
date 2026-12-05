# NRX3 coding standards kit

Standards that Claude Code agents follow when they write and review code: an agent-conduct charter for every
project, and coding standards for **C#, Go, Rust, TypeScript/JavaScript, Angular, React and SQL (SQL Server T-SQL, PostgreSQL)**. One copy
goes into each project.

## Four levels

| Level | What | Developer side | Reviewer side |
|---|---|---|---|
| 0. Agent conduct | NRX3 agentic development charter: coherence, lifecycle, languages, no orphans, no workarounds, scope, honest reporting, Definition of Done | `.claude/rules/nrx3-standards/agent-conduct.md` (AG-xx), loaded at every session | `review/agent-conduct-rev.md` |
| 1. Code quality | Clean Code, Code Complete, The Pragmatic Programmer | `.claude/rules/nrx3-standards/code-quality.md` (CQ-xx) | `review/code-quality-rev.md` |
| 2. Language rules | Microsoft (C#, T-SQL), Google (Go, Rust, TS/JS), Angular, React, PostgreSQL manual and wiki | `.claude/rules/nrx3-standards/<lang>-dev.md` | `review/<lang>-rev.md` |
| 3. Architecture and design | SOLID, coupling, boundaries, ADRs | skill `.claude/skills/architecture-design/` (AR-xx) | `review/architecture-rev.md` |

Every rule has an ID (`AG-16`, `CS-21`, `GO-14`, `RX-08`...), a strength (MUST blocks a review, SHOULD needs a
written reason to deviate; every agent-conduct rule is a MUST) and a source tag. Each rule lives in one place only.
Universal rules are in the kit; each project's own parameters (lifecycle, languages, working documents, build and test
commands) are in its `.claude/nrx3-standards/config.json`. All sources, the way rules were derived, what was set aside and what is not covered:
`template/claude/nrx3-standards/SOURCES.md` (installed as `.claude/nrx3-standards/SOURCES.md`).

## How Claude is made to follow it

Instructions alone are not enforced: Claude Code treats rule files as context, and the more instructions it holds,
the less reliably it follows each one (sources in SOURCES.md). So the kit uses three levels of control:

1. **Rules that load by themselves.** `agent-conduct.md` has no `paths:` filter, so it loads at every session start.
   Each `*-dev.md` and `code-quality.md` have one: Claude Code loads them when Claude reads or edits a matching file
   (`csharp-dev.md` for `**/*.cs`, and so on). No rule needs Claude to "decide" to read it. Each file stays under the
   200 lines Anthropic recommends.
2. **Hooks (deterministic).**

   | When | Hook | What it does |
   |---|---|---|
   | Session start, resume, `/clear`, after a compaction | `session` | Injects the project parameters (lifecycle, language per category, working documents, build and test commands). A missing parameter: Claude must ask the human before any other work. |
   | Before a `Write`, `Edit` or shell command | `guard` | A change to `config.json`, the kit's files or `.claude/settings.json` needs the human's approval (Claude Code asks). Shell commands are matched on their text: usual ways of writing a file, not every one. |
   | After every `Write` / `Edit` | `format` | Runs the formatter of that file's language on that file (`dotnet format whitespace`, `gofmt`, `rustfmt`, Prettier, `sqlfluff fix`) and remembers that the agent changed files. Never blocks. |
   | When Claude tries to stop | `check` | On the files changed in the working tree: charter checks (backup and temporary files, TODO / FIXME / not-implemented markers, skipped or focused tests, suppressions without a reason, and in `pre-release` history names such as `UserServiceV2` and deprecation markers), the linters of each language, the project's build and test commands, and the agent's report (a `Definition of Done` section or a `Status:` line). Red: Claude may not stop and gets the findings. After 3 refusals in a row it may stop and the user is told what is still red. |

3. **An independent, read-only reviewer.** The `standards-reviewer` subagent (tools: Read, Grep, Glob) checks the
   change against the agent-conduct rules, searching the whole repository for remnants, orphans and missed artifacts,
   then against the code, language and architecture rules. It reports only findings a written rule covers, with the
   rule ID. Ask: *"have the standards-reviewer review this diff"*. In an NRX3 project, call it from the `review-pr`
   skill.

| Stage | Where the charter is applied |
|---|---|
| Project set-up | installer (`--lifecycle` required), then the first session asks for the missing parameters |
| Session start | `session` hook; AG-32 |
| Request analysis, planning | AG-20 to AG-25 (impact, scope, decisions to the human); `architecture-design` skill for design |
| Implementation | rule files; `guard` and `format` hooks |
| Clean-up | AG-16 to AG-19, AG-22; `check` hook (leftovers) and analyzers (unused code) |
| Validation | `check` hook (linters, build, tests, report); AG-34, AG-35 |
| Code review | `standards-reviewer` with `agent-conduct-rev.md` and the language checklists |
| Delivery | the human switches `lifecycle` to `released` (AG-10) by re-running the installer |

This maps to the NRX3 method: the format hook is the language part of **H4**, the stop check covers the lint part of
**H6**, the reviewer feeds **review-pr**. If a project already has its own hook dispatcher, call
`.claude/nrx3-standards/hooks/launch.sh session|guard|format|check` from it instead of adding the hooks twice.

## Get the kit

Requirements: Python 3.8+, Git and, on Windows, Git for Windows (Claude Code runs hooks in Git Bash; without it they
run in PowerShell and the kit's hooks will not start).

Clone the kit once on each machine, anywhere outside your projects:

```
git clone https://github.com/Iv73/nrx3-coding-standards.git C:\tools\nrx3-coding-standards
```

`git pull` in that folder gets a newer kit; re-running the installer then updates a project (see below).

Installer options, for both cases below:

- `--lifecycle pre-release|released` (required): `pre-release` until the first delivery, `released` after. This is a
  human decision; re-run the installer with `released` on the day of the first delivery.
- `--langs`: any of `csharp, go, rust, ts-js, angular, react, tsql, postgresql` (Angular and React add `ts-js`;
  one SQL dialect per project: `tsql` for SQL Server, `postgresql` for PostgreSQL). Optional: without
  it, only the agent-conduct level is installed (a project with no code, or in a language the kit does not cover).
- `--web-dir frontend`: where the web app's `package.json` is, when it is not at the project root.
- `--angular-paths "client/src/**/*.ts,client/src/**/*.html"`: where Angular files are (default `src/...`).
- `--dry-run`: show what would change, change nothing.

The installer copies the kit files under `.claude/`, writes `.claude/nrx3-standards/config.json` (lifecycle and
languages; every other parameter you set is kept), adds the four hooks to `.claude/settings.json` (backup first, never
twice), adds one line to `.gitattributes` so the hook launcher keeps LF line endings and two lines to `.gitignore`
(personal settings, settings backups), and adds tool configs only where the project has none. It never deletes
anything.

### Project parameters

Set them in `.claude/nrx3-standards/config.json` after installing, or let Claude ask you at the first session (it
proposes the change; Claude Code asks you to approve it). `null` means "not set yet": Claude asks. An empty list means
"none / not applicable".

```json
"humanLanguages": {
  "code": ["en"], "comments": ["en"], "tests": ["en"],
  "references": ["fr"], "intent": ["fr"],
  "technicalDocs": ["fr", "de"], "userDocs": ["fr", "de"],
  "humanCommunication": ["fr"], "commits": ["en"], "ui": ["fr", "en"]
},
"workingDocs": { "references": ["docs/references/"], "intent": ["docs/intent/"] },
"verifyCommands": [
  { "name": "build", "command": "dotnet build --nologo" },
  { "name": "tests", "command": "dotnet test --nologo" }
],
"allowedHistoryNames": [],
"allowedHistoryPatterns": []
```

This is an example, not a default: every project chooses its own languages and documents.

## Install in a new project

1. Create the project with its usual tool (`dotnet new`, `ng new`, `npm create vite`, `cargo new`, `go mod init`...)
   and make sure it is a Git repository (`git init` if the tool did not do it). The stop check works on the files Git
   sees as changed.
2. Install the kit:

   ```
   python C:\tools\nrx3-coding-standards\install.py --target C:\path\to\project --lifecycle pre-release --langs csharp,angular,tsql
   ```

3. Set the project parameters (section "Project parameters"): languages per category, working documents, build and
   test commands. If you leave them unset, Claude asks for them at the first session before any other work.
4. Install the tools the hooks call (the installer prints the list; see the table below). For Angular, run
   `ng add angular-eslint`, then copy the NRX3 rules block from `tool-configs/ts-js/eslint.config.mjs` into the
   generated `eslint.config.js`.
5. Commit `.claude/`, `.gitattributes`, `.gitignore` and the tool configs, so every developer and every agent gets the
   same standards.
6. Check it works on this machine (section "Check that it works").

## Integrate into an existing project

The kit is built to land in a project that already has code, settings and tool configs. Do it on a branch, as a pull
request, so the team sees every change.

1. **Start from a clean working tree** (commit or stash), on a new branch. The installer's changes then show up as
   one reviewable diff.
2. **Dry run first:**

   ```
   python C:\tools\nrx3-coding-standards\install.py --target C:\path\to\project --lifecycle released --langs go,react,postgresql --dry-run
   ```

   `--lifecycle`: `released` if the product is already delivered to users, `pre-release` if it is still being built.
   In `pre-release`, the charter asks the agents to remove compatibility code, transition adapters and history from
   active artifacts (AG-11, AG-12): choose it only if nothing depends on them yet.

   Read the list: `create` / `update` lines are what it will write, `keep` lines are your existing files it leaves
   alone. Set `--web-dir` and `--angular-paths` if your layout is not the default.
3. **Install** (same command without `--dry-run`), then set the project parameters (section "Project parameters"),
   or let Claude ask for them at the first session.
4. **Merge your existing tool configs by hand.** When the project already has an `.editorconfig`, an ESLint config,
   a Prettier config, a `rustfmt.toml` or a `.sqlfluff`, the installer keeps yours. Compare with `tool-configs/` and
   copy what you want: the "NRX3 overrides" section at the end of the C# `.editorconfig`, the rules block of
   `eslint.config.mjs`, the `react-hooks` preset.
5. **Existing Claude Code settings.** Your `.claude/settings.json` is kept and the four hooks are added to it (a
   backup `settings.json.bak-<date>` is saved next to it, ignored by Git). If the project already has hooks for the
   same events (for example the NRX3 method's H4 / H6 hooks), remove the kit's entries and call
   `bash .claude/nrx3-standards/hooks/launch.sh session|guard|format|check` from your existing hooks instead, so
   nothing runs twice.
6. **Existing instructions.** Remove from `CLAUDE.md` (or `AGENTS.md`) any rule that now duplicates or contradicts
   the kit (style rules, "don't leave TODOs", language instructions...): when two instructions contradict each other,
   Claude may follow either one. Keep project decisions there or in ADRs; they win over the kit.
7. **Legacy code.** The stop check only runs on files changed in the working tree, so untouched old code never blocks
   anyone. But a touched file is checked as a whole, and `cargo fmt --check` and `cargo clippy` check the whole crate.
   To avoid blocking the first agent that touches an old file, run the formatters once over the whole project in a
   separate pull request ("format only, no behaviour change"), and fix or explicitly allow the existing linter
   warnings. The charter checks only look at added lines, so old TODOs or suppressions in untouched lines never
   block.
8. Install the missing tools, commit on the branch, open the pull request, then check it works (next sections).

**Updating a project to a newer kit:** `git pull` in the kit folder, then run the installer again with the same
options. Kit files are replaced; your project parameters, your `settings.json` and your tool configs are kept.

## Tools per language

| Language | Tools | Tool config added if missing |
|---|---|---|
| C# | .NET SDK (`dotnet format`) | `.editorconfig` (Microsoft dotnet/docs base + NRX3 overrides) |
| Go | Go toolchain | none needed |
| Rust | `rustup component add rustfmt clippy` | `rustfmt.toml` |
| TS/JS | `npm i -D eslint @eslint/js typescript typescript-eslint prettier` | `eslint.config.mjs`, `.prettierrc.json` |
| Angular | `ng add angular-eslint`, then add the NRX3 rules block from `tool-configs/ts-js/eslint.config.mjs` | `.prettierrc.json` |
| React | `npm i -D eslint-plugin-react-hooks` (+ TS/JS tools) | `eslint.config.mjs` with react-hooks, `.prettierrc.json` |
| SQL Server (T-SQL) | `pip install sqlfluff` | `.sqlfluff` (dialect `tsql`) |
| PostgreSQL | `pip install sqlfluff` | `.sqlfluff` (dialect `postgres`) |

A missing tool is reported once per session and does not block, unless `missingTool` is `block` in the config.

## Configuration (`.claude/nrx3-standards/config.json`)

| Key | Default | Meaning |
|---|---|---|
| `lifecycle` | set by the installer (`--lifecycle`) | `pre-release` or `released`; changes only by a human decision |
| `programmingLanguages` | set by the installer (`--langs`) | Languages the hooks handle |
| `humanLanguages` | `null` per category | Language(s) of each category: code, comments, tests, references, intent, technicalDocs, userDocs, humanCommunication, commits, ui |
| `workingDocs` | `null` | Paths of the References and Intent documents (`[]` for none) |
| `verifyCommands` | `[]` | Build and test commands run by the stop hook (`name`, `command`, optional `cwd`) |
| `allowedHistoryNames` | `[]` | Names accepted despite a history word (`ApiV2Client` for a real v2 API, say) |
| `allowedHistoryPatterns` | `[]` | Regular expressions (Python syntax, searched in the name, case-sensitive) for families of such names: `^New[A-Z]` when `New` prefixes creation inputs (`NewAccountBody`), `Backup` when backup is a feature of the product. An invalid expression blocks the stop until the human fixes it |
| `sqlDialect` | set by the installer: `tsql` or `postgres` | SQLFluff dialect, used when the project has no `.sqlfluff` |
| `missingTool` | `warn` | `block` to refuse to stop when a check's tool is missing |
| `maxStopBlocks` | `3` | Refusals in a row before Claude may stop (Claude Code itself caps at 8) |
| `typeCheck` | `false` | Also run `tsc --noEmit -p tsconfig.json` (turn on if nothing else type-checks before a PR) |
| `commandTimeoutSeconds` | `300` | Per tool run |
| `exclude` | vault, build output, generated code | Globs the hooks never touch |

## Check that it works (do this on each machine that runs agents)

1. `python tests/run_tests.py`: installs the kit in a scratch project and feeds each hook the events Claude Code
   sends. Languages whose tools are missing show as SKIP. On Windows it uses Git Bash, as Claude Code does.
2. In a project, start Claude Code, ask it to open a `.cs` (or `.go`, `.ts`...) file, then run `/context`: the
   matching `*-dev.md` must be listed. Users have reported versions where path-scoped rules did not load; if yours
   is one, the hooks and the reviewer still apply, and the `InstructionsLoaded` hook can log what loads.
3. Start a session: Claude must state the project parameters it received, or ask for the missing ones.
4. Ask Claude for a change that breaks a lint rule (for example `==` in TypeScript), or that leaves a `TODO`: it must
   not be able to finish until it fixes it, and its last message must carry a `Definition of Done`.

## Adapting it to a project

- **Do not edit the kit files in a project**: the next update replaces them. Put project rules in the project's
  decisions (ADRs, vault) or in your own file, for example `.claude/rules/project-conventions.md`. Accepted project
  decisions and explicit human decisions win over the kit (`code-quality.md`, precedence).
- To change a rule for every project, change it here, with its source, and re-run the installer in each project.

## Limits, stated plainly

- Rules and the reviewer are guidance to a model, not a guarantee; only the hooks are enforced by Claude Code.
- The charter checks are pattern matches on file names and added lines: they catch the usual spellings of
  leftovers, skipped tests, suppressions and history names, not every one. They can also flag a legitimate name; the
  human then adds it to `allowedHistoryNames`, or a pattern for a whole family of names to
  `allowedHistoryPatterns`.
- No tool in the kit verifies these charter rules: orphans outside code (documentation sections, translation keys,
  configuration keys), a concept renamed in one artifact but not the others, the language a text is written in, the
  completeness of an impact analysis, the truth of the agent's report. They rest on the rules and on the independent
  reviewer.
- No published study measures this setup (rules plus hooks plus reviewer). It is built on Claude Code's documented
  mechanisms and the sources in SOURCES.md, and should be measured on real projects.
- Tested on Linux with Go 1.24, Rust 1.97, SQLFluff 4.6, ESLint, typescript-eslint, eslint-plugin-react-hooks and
  Prettier (kit 1.1.0: all 58 tests green). The C# hooks were tested there with a stand-in for `dotnet`, because the
  .NET SDK was not available.
- Tested on Windows 11 with Git Bash, Python 3.14, Node 24, Go and Rust (kit 1.2.0: 54 passed, 3 skipped). Skipped:
  the SQL and PostgreSQL lint tests (SQLFluff not installed) and the C# stand-in test, which runs only on Linux and
  macOS. The C# hooks with the real .NET SDK still need a run on a real project before you rely on them.

## License

MIT, see [LICENSE](LICENSE). Third-party material keeps its own license: the base of `tool-configs/csharp/.editorconfig`
comes from Microsoft's dotnet/docs repository (MIT, Copyright (c) Microsoft Corporation, notice kept in the file). The
rules summarise the guides listed in SOURCES.md in the kit's own words and link to them; those guides remain under
their authors' terms.
