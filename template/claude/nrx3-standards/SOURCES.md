# NRX3 coding standards: sources

Every rule in the kit carries a tag naming its source. All sources were opened and read on **2026-12-05**, from the
pages below or their public source repositories (PostgreSQL manual: documentation sources of versions 18 and 19). Mention them to the client when setting up a project (NRX3 method,
rule 0.7).

## How rules were derived

- The kit **summarises** the sources in its own words; it does not copy them. Read the source when a rule is unclear.
- **Strength.** MUST and SHOULD follow RFC 2119. Where the source uses those words (Google guides) or says "never",
  "do not", "always", the kit keeps that strength. Where a source states a practice without a strength (Microsoft's
  conventions, the book summaries), the kit uses SHOULD, and MUST only when breaking the practice causes a defect,
  a security hole or an unreviewable change. That reading is the kit's.
- **Three origins, never mixed** (NRX3 rule 9): a tag in the table below is a published source; `[NRX3]` is the
  NRX3 agentic development charter (Yves Larouche, 2026: the source of `agent-conduct.md`), a kit decision or a
  practice from the NRX3 method. None of these has been measured by a study.
- Book summaries ([CC], [CLEAN], [PP]) are third-party summaries of the books, not the books.

## Sources of the rules

| Tag | Source | Used for |
|---|---|---|
| CC | *Code Complete* (Steve McConnell), agent rule file by ciembor: <https://github.com/ciembor/agent-rules-books/blob/main/code-complete/code-complete.md> | Level 1: routines, data, control flow, defensive programming, errors, comments, refactoring, tests |
| CLEAN | *Clean Code* (Robert C. Martin), summary by wojteklu: <https://gist.github.com/wojteklu/73c6914cc446146b8b533c0988cf8d29> | Level 1 and 3: names, functions, comments, objects, tests, design rules |
| PP | *The Pragmatic Programmer* (Hunt, Thomas), notes by HugoMatilla: <https://github.com/HugoMatilla/The-Pragmatic-Programmer/blob/master/readme.md> | Level 1 and 3: DRY, orthogonality, Law of Demeter, crash early, contracts, resources, design to test |
| SOLID | SOLID principles, summary by h-fares: <https://github.com/h-fares/solid-principles/blob/main/README.md> | Level 3: AR-01 to AR-05 |
| ADR | Architecture Decision Record, martinfowler.com: <https://martinfowler.com/bliki/ArchitectureDecisionRecord.html> (already cited by the NRX3 method) | Level 3: AR-16 |
| MS-CONV | Microsoft, Common C# code conventions: <https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions> | C# |
| MS-NAMES | Microsoft, C# identifier naming rules and conventions: <https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/identifier-names> | C# names |
| GO-GUIDE | Google Go Style Guide, Guide: <https://google.github.io/styleguide/go/guide> | Go principles, gofmt, MixedCaps, line length |
| GO-DEC | Google Go Style Guide, Decisions: <https://google.github.io/styleguide/go/decisions> | Go names, comments, imports, errors, language, tests |
| GO-BP | Google Go Style Guide, Best Practices: <https://google.github.io/styleguide/go/best-practices> | Go error wrapping, interfaces, util packages, global state, tests |
| RUST | Google Rust Style Guide: <https://google.github.io/styleguide/rustguide.html> | Rust (it defers to the official Rust Style Guide and Rust API Guidelines) |
| GTS | Google TS/JS Style Guide: <https://google.github.io/styleguide/tsguide.html> | TypeScript and JavaScript |
| GJS | Google JavaScript Style Guide: <https://google.github.io/styleguide/jsguide.html> | JavaScript; no longer updated, Google points to the TS guide |
| ANGULAR | Angular coding style guide: <https://angular.dev/style-guide> | Angular |
| REACT | Rules of React: <https://react.dev/reference/rules> | React |
| REACT-LINT | eslint-plugin-react-hooks: <https://react.dev/reference/eslint-plugin-react-hooks> | React lint enforcement |
| MS-PROC | Microsoft, CREATE PROCEDURE (Transact-SQL), Best practices: <https://learn.microsoft.com/en-us/sql/t-sql/statements/create-procedure-transact-sql> | SQL |
| MS-TSQLCONV | Microsoft, Transact-SQL syntax conventions: <https://learn.microsoft.com/en-us/sql/t-sql/language-elements/transact-sql-syntax-conventions-transact-sql> | SQL: schema names, semicolons, `N` prefix only (see below) |
| MS-SQLINJ | Microsoft, SQL injection: <https://learn.microsoft.com/en-us/sql/relational-databases/security/sql-injection> | SQL and data access |
| PG-SYNTAX | PostgreSQL manual, Lexical structure (identifiers and case folding): <https://www.postgresql.org/docs/current/sql-syntax-lexical.html> | PostgreSQL names |
| PG-SCHEMAS | PostgreSQL manual, Schemas, usage patterns and `search_path`: <https://www.postgresql.org/docs/current/ddl-schemas.html> | PostgreSQL schemas and privileges |
| PG-FUNC | PostgreSQL manual, CREATE FUNCTION, "Writing SECURITY DEFINER Functions Safely": <https://www.postgresql.org/docs/current/sql-createfunction.html> | PostgreSQL function security |
| PG-PLPGSQL | PostgreSQL manual, PL/pgSQL: executing dynamic commands and trapping errors: <https://www.postgresql.org/docs/current/plpgsql-statements.html>, <https://www.postgresql.org/docs/current/plpgsql-control-structures.html> | PostgreSQL dynamic SQL, `EXCEPTION` blocks |
| PG-TYPES | PostgreSQL manual, character types and date/time types: <https://www.postgresql.org/docs/current/datatype-character.html>, <https://www.postgresql.org/docs/current/datatype-datetime.html> | PostgreSQL types |
| PG-IDENTITY | PostgreSQL manual, Identity columns: <https://www.postgresql.org/docs/current/ddl-identity-columns.html> | PostgreSQL generated keys |
| PG-FK | PostgreSQL manual, Constraints, foreign keys (index on referencing columns): <https://www.postgresql.org/docs/current/ddl-constraints.html> | PostgreSQL foreign keys |
| PG-WIKI | PostgreSQL wiki, "Don't Do This" (community-maintained, last edited 2026-11-11): <https://wiki.postgresql.org/wiki/Don%27t_Do_This> | PostgreSQL types, queries, design, access |
| RUST-LINT | Rust Reference, lint reasons (`reason = "..."`) and `#[expect]`: <https://doc.rust-lang.org/reference/attributes/diagnostics.html>; stabilised by <https://github.com/rust-lang/rust/pull/120924> | AG-27, Rust form |
| ESLINT-DESC | ESLint, configuring rules: description after `--` in disable comments: <https://eslint.org/docs/latest/use/configure/rules> | AG-27, TS/JS form |

## Sources of the tool configurations

| File | Source |
|---|---|
| `.editorconfig` (C#) | dotnet/docs repository `.editorconfig`, suggested by MS-CONV as a starting point: <https://github.com/dotnet/docs/blob/main/.editorconfig> (MIT). The "NRX3 overrides" section at its end is the kit's. |
| `dotnet format` options | <https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format> |
| `eslint.config.mjs` | typescript-eslint quickstart: <https://typescript-eslint.io/getting-started/>; React preset: REACT-LINT. The rules block mapping kit rule IDs to ESLint rules is the kit's. |
| Angular ESLint | angular-eslint (`ng add angular-eslint`): <https://github.com/angular-eslint/angular-eslint> |
| `rustfmt.toml` | Options listed in RUST, "Use the appropriate formatting tool" |
| `.sqlfluff` | SQLFluff: <https://github.com/sqlfluff/sqlfluff> (`tsql` and `postgres` dialects; behaviour checked with sqlfluff 4.6.0) |
| `.prettierrc.json` | Kit choice matching GTS (single quotes, semicolons) and GJS (+2 indentation) |

## Sources of the mechanism (how Claude follows the kit)

| Source | What it supports |
|---|---|
| Claude Code, memory and rules: <https://code.claude.com/docs/en/memory> | Path-scoped rules load when Claude reads or edits a matching file; instructions are context, not enforcement; target under 200 lines per file |
| Claude Code, best practices: <https://code.claude.com/docs/en/best-practices> | Hooks for what must always happen; read-only reviewer subagent; skills for procedures |
| Claude Code, hooks: <https://code.claude.com/docs/en/hooks> | SessionStart sources (`startup`, `resume`, `clear`, `compact`) and plain-text output added as context; PreToolUse `permissionDecision` (`ask`); PostToolUse and Stop events, exit code 2, `stop_hook_active`, `last_assistant_message`, cap of 8 consecutive Stop continuations, `shell` on Windows |
| Claude Code, subagents: <https://code.claude.com/docs/en/sub-agents> | `tools` field, project agents in `.claude/agents/`, "use proactively" |
| Claude Code, skills: <https://code.claude.com/docs/en/skills> | Skill location, description, size under 500 lines |
| Jaroslawicz et al., *How Many Instructions Can LLMs Follow at Once?* (IFScale): <https://arxiv.org/abs/2507.11538> | Why rules are short and split by language: the best models reached 68% accuracy at 500 simultaneous instructions |
| HumanLayer, *Writing a good CLAUDE.md*: <https://www.humanlayer.dev/blog/writing-a-good-claude-md> | "Never send an LLM to do a linter's job": formatting and lint go to tools |
| Anthropic, code-review plugin: <https://github.com/anthropics/claude-code/blob/main/plugins/code-review/README.md> | Reviewer reports only findings a written guideline mentions, filters low confidence and what linters catch |

## Sources considered and set aside

- **rustc-dev-guide, Conventions** (<https://rustc-dev-guide.rust-lang.org/conventions.html>): written for
  contributors to the Rust compiler itself, not for application code.
- **Transact-SQL syntax conventions**: describes the notation of Microsoft's syntax diagrams; it is not a coding style
  guide. Only its three recommendations listed above are used.
- **Microsoft C# conventions, items specific to documentation samples**: the 65-character line limit and the
  "teaching" choices are set aside, as the page itself explains they serve the docs.
- **Google guide sections for specific codebases** (Chromium, Fuchsia, Android, Google-internal tools) are left out.

## Gaps (no rule in the kit, decide per project in an ADR)

- No published design-pattern catalogue was among the chosen sources: AR-12 asks for a stated reason instead.
- C#: nullable reference types, logging, DI container, solution layout.
- SQL Server: naming of tables, columns, keys and procedures; keyword case (SQLFluff defaults apply).
- PostgreSQL: explicit transactions, `SELECT *` and naming beyond lower case with underscores: the PostgreSQL sources
  read give no rule; decide per project.
- TypeScript: file naming outside Angular (Google's guide uses its own internal conventions).
