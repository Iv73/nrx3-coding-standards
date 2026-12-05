# Review checklist: TypeScript and JavaScript (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/ts-js-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- `any` without a justified suppression comment; `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck` (TS-27, TS-28).
- Unjustified `as` or `!` assertions (TS-29).
- Exported API without explicit types (TS-30).
- Default exports, mutable exports, namespaces, static-only container classes (TS-01 to TS-04).
- Empty `catch` without a comment; throwing non-`Error` values (TS-24, TS-25).
- `#private` fields instead of TypeScript visibility; missing `readonly` (TS-12).
- Impure getters, side effects in parameter initializers (TS-20).
- Prototype manipulation or changes to built-ins (TS-15); `eval`, `with` (TS-34).
- Import cycles (TS-06).
- Names: casing table, acronyms as words, type information in names (TS-35, TS-36).

## Enforced by tools (do not report)

Formatting, and whatever the project's ESLint config reports (`eqeqeq`, `no-var`, `prefer-const`, braces and the
typescript-eslint recommended rules when enabled): ESLint and Prettier run before the developer stops.
