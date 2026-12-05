# Review checklist: Rust (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/rust-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- `unsafe` without a `SAFETY:` comment, a `# Safety` section and a justification (RS-20, MUST).
- Unstable features, `catch_unwind`, code before `main()`, `#[doc(hidden)]` access (RS-21, RS-23).
- `.clone()` used to dodge the borrow checker (RS-07).
- Wrong error mechanism: `panic!` for recoverable failures, `Option` hiding a cause the caller needs (RS-11, MUST).
- `unwrap()` where pattern matching or `expect("reason")` is required (RS-24).
- Glob imports outside the allowed cases (RS-03).
- `bool` parameters with unclear meaning at the call site (RS-10).
- Traits defined only to organize code (RS-14).
- Library code: missing `#[non_exhaustive]`, `#[must_use]`, docs on public API (RS-16, RS-17, RS-29).
- Long combinator chains that hurt readability (RS-26).

## Enforced by tools (do not report)

Formatting (`cargo fmt --check`) and Clippy warnings (`cargo clippy -- -D warnings`): both run before the developer
stops.
