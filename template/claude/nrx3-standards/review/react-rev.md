# Review checklist: React (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/react-dev.md`. Also apply `ts-js-rev.md` and `code-quality-rev.md`.
Every React rule is a MUST: a violation is blocking.

## Check by reading

- Side effects during render: fetching, subscriptions, writes to external variables in the component body (RX-02).
- Mutation of props, state, Hook arguments or return values, or of values already used in JSX (RX-03 to RX-05).
- Output that depends on something other than props, state and context (for example `Date.now()` in render) (RX-01).
- Component functions called directly instead of used in JSX (RX-06).
- Hooks passed as values, chosen dynamically, or called from plain functions (RX-07, RX-09).
- Hooks after an early return or inside conditions, loops or `try` blocks (RX-08).
- Disabled `react-hooks` lint rules without a written reason (RX-10).

## Enforced by tools (do not report)

What `eslint-plugin-react-hooks` reports (Rules of Hooks, exhaustive dependencies, compiler diagnostics): ESLint runs
before the developer stops. Rules the lint cannot see, such as mutation through a helper function, stay in the list
above.
