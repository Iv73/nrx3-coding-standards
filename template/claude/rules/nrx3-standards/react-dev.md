---
paths:
  - "**/*.{tsx,jsx}"
---

# NRX3 standards, level 2: React (developer)

Applies to React files (TSX/JSX; add hook files in `.ts` to the paths if the project keeps them apart), on top of
`ts-js-dev.md`, which this file overrides where they disagree. MUST and SHOULD as defined in `code-quality.md`;
sources in `.claude/nrx3-standards/SOURCES.md`.

Main source: the Rules of React [REACT]. React calls them rules, not guidelines: breaking one likely means a bug. That
is why every rule below is a MUST. React recommends Strict Mode and its ESLint plugin to enforce them [REACT]; the kit
runs `eslint-plugin-react-hooks` before you stop [REACT-LINT].

## Components and Hooks must be pure

- **RX-01** MUST: Components and Hooks are idempotent: the same props, state and context always give the same output.
  [REACT]
- **RX-02** MUST: Side effects run outside render: in event handlers or effects, never in the component body during
  rendering. [REACT]
- **RX-03** MUST: Props and state are immutable snapshots for a render. Never mutate them; use the state setter with
  a new value. [REACT]
- **RX-04** MUST: Values passed to a Hook, and values a Hook returns, are not modified afterwards. [REACT]
- **RX-05** MUST: Do not mutate a value after it has been used in JSX; do the mutation before creating the JSX.
  [REACT]
- Local mutation of a value created during the same render is allowed, as are lazy initialization and DOM changes
  outside render, as the React page describes. [REACT]

## React calls Components and Hooks

- **RX-06** MUST: Use components only in JSX; never call a component function directly. [REACT]
- **RX-07** MUST: Never pass a Hook around as a regular value, mutate it dynamically or choose it dynamically; call
  Hooks only inside components or other Hooks. [REACT]

## Rules of Hooks

- **RX-08** MUST: Call Hooks only at the top level of a component or custom Hook: not in loops, conditions, nested
  functions, or `try` / `catch` / `finally`, and before any early return. [REACT]
- **RX-09** MUST: Call Hooks only from React function components or custom Hooks, never from plain JavaScript
  functions. [REACT]

## Enforcement

- **RX-10** MUST: Do not disable `eslint-plugin-react-hooks` rules (`rules-of-hooks`, `exhaustive-deps`, compiler
  rules) to silence a warning; fix the code. If a suppression is truly needed, explain it in a comment and in the
  pull request. [REACT-LINT] [NRX3]
