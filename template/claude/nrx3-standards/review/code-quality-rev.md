# Review checklist: code quality (level 1, every language)

Rules and IDs: `.claude/rules/nrx3-standards/code-quality.md`. Severity: MUST is blocking, SHOULD without a written
reason is non-blocking. Dead code, scope, hidden problems and the Definition of Done are checked with
`agent-conduct-rev.md`.

## Check by reading (no tool catches these)

- Names: purpose clear without reading the body (CQ-01); magic numbers and sentinels (CQ-02).
- Routines: one purpose (CQ-06), mode-switching boolean parameters (CQ-07), hidden side effects (CQ-09).
- Trust boundaries: every external input validated (CQ-16).
- Code that continues from an impossible state (CQ-17).
- Resources released on every path, error path included (CQ-20).
- Comments that no longer match the code (CQ-22).
- Duplicated knowledge: a rule, value or algorithm now lives in two places (CQ-23).
- Bug fixes without a test that reproduces the bug (CQ-30).
- Code the author could not explain, copied or generated (CQ-32): ask when in doubt.
- Tests: one behaviour each, independent, deterministic (CQ-33); normal, boundary and invalid inputs (CQ-34).

## Usually caught by tools (do not report unless the tool is absent)

Unused variables, imports and private members, and unreachable code that the language's compiler or linter flags.
