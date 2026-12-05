# NRX3 coding standards kit

Coding standards that Claude Code agents follow when they write and review code, for **C#, Go, Rust,
TypeScript/JavaScript, Angular, React and SQL (T-SQL)**. One copy goes into each project.

## Three levels

| Level | What | Developer side | Reviewer side |
|---|---|---|---|
| 1. Code quality | Clean Code, Code Complete, The Pragmatic Programmer | `.claude/rules/nrx3-standards/code-quality.md` (CQ-xx) | `review/code-quality-rev.md` |
| 2. Language rules | Microsoft (C#, T-SQL), Google (Go, Rust, TS/JS), Angular, React | `.claude/rules/nrx3-standards/<lang>-dev.md` | `review/<lang>-rev.md` |
| 3. Architecture and design | SOLID, coupling, boundaries, ADRs | skill `.claude/skills/architecture-design/` (AR-xx) | `review/architecture-rev.md` |

Every rule has an ID (`CS-21`, `GO-14`, `RX-08`...), a strength (MUST blocks a review, SHOULD needs a written reason
to deviate) and a source tag. All sources, the way rules were derived, what was set aside and what is not covered:
`template/claude/nrx3-standards/SOURCES.md` (installed as `.claude/nrx3-standards/SOURCES.md`).

## How Claude is made to follow it

Instructions alone are not enforced: Claude Code treats rule files as context, and the more instructions it holds,
the less reliably it follows each one (sources in SOURCES.md). So the kit uses three mechanisms:

1. **Rules that load by themselves.** Each `*-dev.md` has a `paths:` filter: Claude Code loads it when Claude reads
   or edits a matching file (`csharp-dev.md` for `**/*.cs`, and so on). No rule needs Claude to "decide" to read it.
   Each file stays well under the 200 lines Anthropic recommends.
2. **Hooks that run the tools (guaranteed).**
   - After every `Write` / `Edit`: the formatter of that file's language runs on that file
     (`dotnet format whitespace`, `gofmt`, `rustfmt`, Prettier, `sqlfluff fix`). It never blocks.
   - When Claude tries to stop: the linters run on the files changed in the working tree (`dotnet format
     --verify-no-changes`, `gofmt -l` + `go vet`, `cargo fmt --check` + `cargo clippy -D warnings`, ESLint + Prettier,
     `sqlfluff lint`). Red: Claude may not stop and gets the tool output. After 3 refusals in a row it may stop and
     the user is told what is still red.
3. **A read-only reviewer.** The `standards-reviewer` subagent (tools: Read, Grep, Glob) reads the dev rules and the
   review checklists of the languages in the change, and reports only findings a written rule covers, with the rule
   ID. Ask: *"have the standards-reviewer review this diff"*. In an NRX3 project, call it from the `review-pr` skill.

This maps to the NRX3 method: the format hook is the language part of **H4**, the stop check the lint part of **H6**,
the reviewer feeds **review-pr**. If a project already has its own H4/H6 dispatcher, call
`.claude/nrx3-standards/hooks/launch.sh format|check` from it instead of adding the hooks twice.

## Get the kit

Requirements: Python 3.8+, Git and, on Windows, Git for Windows (Claude Code runs hooks in Git Bash; without it they
run in PowerShell and the kit's hooks will not start).

Clone the kit once on each machine, anywhere outside your projects:

```
git clone https://github.com/Iv73/nrx3-coding-standards.git C:\tools\nrx3-coding-standards
```

`git pull` in that folder gets a newer kit; re-running the installer then updates a project (see below).

Installer options, for both cases below:

- `--langs`: any of `csharp, go, rust, ts-js, angular, react, sql` (Angular and React add `ts-js`).
- `--web-dir frontend`: where the web app's `package.json` is, when it is not at the project root.
- `--angular-paths "client/src/**/*.ts,client/src/**/*.html"`: where Angular files are (default `src/...`).
- `--dry-run`: show what would change, change nothing.

The installer copies the kit files under `.claude/`, writes `.claude/nrx3-standards/config.json`, adds the two hooks
to `.claude/settings.json` (backup first, never twice), adds one line to `.gitattributes` so the hook launcher keeps
LF line endings, and adds tool configs only where the project has none. It never deletes anything.

## Install in a new project

1. Create the project with its usual tool (`dotnet new`, `ng new`, `npm create vite`, `cargo new`, `go mod init`...)
   and make sure it is a Git repository (`git init` if the tool did not do it). The stop check works on the files Git
   sees as changed.
2. Install the kit:

   ```
   python C:\tools\nrx3-coding-standards\install.py --target C:\path\to\project --langs csharp,angular,sql
   ```

3. Install the tools the hooks call (the installer prints the list; see the table below). For Angular, run
   `ng add angular-eslint`, then copy the NRX3 rules block from `tool-configs/ts-js/eslint.config.mjs` into the
   generated `eslint.config.js`.
4. Add `.claude/settings.local.json` to `.gitignore` (personal settings), then commit `.claude/`, `.gitattributes`
   and the tool configs, so every developer and every agent gets the same standards.
5. Check it works on this machine (section "Check that it works").

## Integrate into an existing project

The kit is built to land in a project that already has code, settings and tool configs. Do it on a branch, as a pull
request, so the team sees every change.

1. **Start from a clean working tree** (commit or stash), on a new branch. The installer's changes then show up as
   one reviewable diff.
2. **Dry run first:**

   ```
   python C:\tools\nrx3-coding-standards\install.py --target C:\path\to\project --langs csharp,react,sql --dry-run
   ```

   Read the list: `create` / `update` lines are what it will write, `keep` lines are your existing files it leaves
   alone. Set `--web-dir` and `--angular-paths` if your layout is not the default.
3. **Install** (same command without `--dry-run`).
4. **Merge your existing tool configs by hand.** When the project already has an `.editorconfig`, an ESLint config,
   a Prettier config, a `rustfmt.toml` or a `.sqlfluff`, the installer keeps yours. Compare with `tool-configs/` and
   copy what you want: the "NRX3 overrides" section at the end of the C# `.editorconfig`, the rules block of
   `eslint.config.mjs`, the `react-hooks` preset.
5. **Existing Claude Code settings.** Your `.claude/settings.json` is kept and the two hooks are added to it (a
   backup `settings.json.bak-<date>` is saved next to it). If the project already formats on edit or gates the stop
   (for example the NRX3 method's H4 / H6 hooks), remove the kit's two entries and call
   `bash .claude/nrx3-standards/hooks/launch.sh format|check` from your existing hook instead, so nothing runs twice.
6. **Existing instructions.** Remove from `CLAUDE.md` (or `AGENTS.md`) any style rule that now duplicates or
   contradicts the kit: when two instructions contradict each other, Claude may follow either one. Keep project
   decisions there or in ADRs; they win over the kit.
7. **Legacy code.** The stop check only runs on files changed in the working tree, so untouched old code never blocks
   anyone. But a touched file is checked as a whole, and `cargo fmt --check` and `cargo clippy` check the whole crate.
   To avoid blocking the first agent that touches an old file, run the formatters once over the whole project in a
   separate pull request ("format only, no behaviour change"), and fix or explicitly allow the existing linter
   warnings.
8. Install the missing tools, commit on the branch, open the pull request, then check it works (next sections).

**Updating a project to a newer kit:** `git pull` in the kit folder, then run the installer again with the same
options. Kit files are replaced; your `config.json` settings, your `settings.json` and your tool configs are kept.

## Tools per language

| Language | Tools | Tool config added if missing |
|---|---|---|
| C# | .NET SDK (`dotnet format`) | `.editorconfig` (Microsoft dotnet/docs base + NRX3 overrides) |
| Go | Go toolchain | none needed |
| Rust | `rustup component add rustfmt clippy` | `rustfmt.toml` |
| TS/JS | `npm i -D eslint @eslint/js typescript typescript-eslint prettier` | `eslint.config.mjs`, `.prettierrc.json` |
| Angular | `ng add angular-eslint`, then add the NRX3 rules block from `tool-configs/ts-js/eslint.config.mjs` | `.prettierrc.json` |
| React | `npm i -D eslint-plugin-react-hooks` (+ TS/JS tools) | `eslint.config.mjs` with react-hooks, `.prettierrc.json` |
| SQL | `pip install sqlfluff` | `.sqlfluff` (T-SQL) |

A missing tool is reported once per session and does not block, unless `missingTool` is `block` in the config.

## Configuration (`.claude/nrx3-standards/config.json`)

| Key | Default | Meaning |
|---|---|---|
| `languages` | set by the installer | Languages the hooks handle |
| `sqlDialect` | `tsql` | Used when the project has no `.sqlfluff` |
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
3. Ask Claude for a change that breaks a lint rule (for example `==` in TypeScript): it must not be able to finish
   until it fixes it.

## Adapting it to a project

- **Do not edit the kit files in a project**: the next update replaces them. Put project rules in the project's
  decisions (ADRs, vault) or in your own file, for example `.claude/rules/project-conventions.md`. Accepted project
  decisions win over the kit (`code-quality.md`, precedence).
- To change a rule for every project, change it here, with its source, and re-run the installer in each project.

## Limits, stated plainly

- Rules and the reviewer are guidance to a model, not a guarantee; only the hooks are enforced by Claude Code.
- No published study measures this setup (per-language rules plus hooks plus reviewer). It is built on Claude Code's
  documented mechanisms and the sources in SOURCES.md, and should be measured on real projects.
- Tested on Linux with Go 1.24, Rust 1.97, SQLFluff 4.6, ESLint, typescript-eslint, eslint-plugin-react-hooks and
  Prettier (all 30 tests green). The C# hooks were tested with a stand-in for `dotnet`, because the .NET SDK was not
  available in the test environment: run the tests on a machine with the SDK, and on Windows, before relying on them.

## License

MIT, see [LICENSE](LICENSE). Third-party material keeps its own license: the base of `tool-configs/csharp/.editorconfig`
comes from Microsoft's dotnet/docs repository (MIT, Copyright (c) Microsoft Corporation, notice kept in the file). The
rules summarise the guides listed in SOURCES.md in the kit's own words and link to them; those guides remain under
their authors' terms.
