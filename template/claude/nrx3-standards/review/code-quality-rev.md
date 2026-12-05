# Review checklist: code quality (level 1, every language)

Rules and IDs: `.claude/rules/nrx3-standards/code-quality.md`. Severity: MUST is blocking, SHOULD without a written
reason is non-blocking.

## Check by reading (no tool catches these)

- Names: purpose clear without reading the body (CQ-01); magic numbers and sentinels (CQ-02).
- Routines: one purpose (CQ-06), mode-switching boolean parameters (CQ-07), hidden side effects (CQ-09).
- Dead or commented-out code left in the change (CQ-15).
- Trust boundaries: every external input validated (CQ-17).
- Errors swallowed, or ignored without a comment (CQ-18); code that continues from an impossible state (CQ-19).
- Resources released on every path, error path included (CQ-22).
- Comments that no longer match the code (CQ-24).
- Duplicated knowledge: a rule, value or algorithm now lives in two places (CQ-25).
- Scope creep: changes unrelated to the task (CQ-31).
- Bug fixes without a test that reproduces the bug (CQ-33).
- Code the author could not explain, copied or generated (CQ-35): ask when in doubt.
- Tests: one behaviour each, independent, deterministic (CQ-36); the pull request states that all tests pass (CQ-38).

## Usually caught by tools (do not report unless the tool is absent)

Unused variables and unreachable code that the language's compiler or linter flags.
