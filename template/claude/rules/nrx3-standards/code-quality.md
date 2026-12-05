---
paths:
  - "**/*.{cs,go,rs,ts,tsx,mts,cts,js,jsx,mjs,cjs,sql}"
---

# NRX3 standards, level 1: code quality (every language)

This file loads when you read or edit a code file. Apply it together with `agent-conduct.md` (always loaded), the
language file for that file (`*-dev.md` in this folder) and, for design work, the `architecture-design` skill. Dead
code, scope, hidden problems and the Definition of Done are ruled once, in `agent-conduct.md`.

- **MUST**: required. A violation blocks the review. **SHOULD**: strong default. Deviate only with a reason written
  in a code comment or in the pull request.
- Tags in brackets name the source. The full list is in `.claude/nrx3-standards/SOURCES.md`. `[NRX3]` marks a kit
  decision that is not taken from a published source.
- **Precedence when two rules conflict:** 1) the project's accepted decisions (ADRs, vault) and explicit human
  decisions; 2) `agent-conduct.md`; 3) the language file; 4) this file; 5) the style of the surrounding code. Name the
  conflict in the pull request.
- **Formatting belongs to the tools.** The hooks run the formatter after each edit and the linters before you stop.
  Never hand-format against the formatter, never disable a linter rule to get green without a written reason.

## Names

- **CQ-01** MUST: Names reveal purpose. A reader knows what a variable holds or what a routine does without reading
  its body. [CC] [CLEAN]
- **CQ-02** MUST: No magic numbers or unexplained sentinel values. Use named constants that state the meaning and,
  where relevant, the unit. [CC] [CLEAN]
- **CQ-03** SHOULD: Names are pronounceable and searchable, with no type encodings or prefixes beyond what the
  language file requires. [CLEAN]
- **CQ-04** SHOULD: Make meaningful distinctions: no `data1` / `data2`, no `info` next to `data` for the same thing.
  [CLEAN]
- **CQ-05** SHOULD: One word per concept across the codebase, taken from the project glossary when there is one.
  [CLEAN] [PP]

## Routines (functions, methods)

- **CQ-06** MUST: One routine, one purpose. Its name describes the result or the action, not the implementation.
  [CC] [CLEAN]
- **CQ-07** MUST: No boolean parameter that switches the routine's mode. Split the routine, or use an enum or a
  named option. [CC] [CLEAN]
- **CQ-08** SHOULD: Keep parameter lists short. Group parameters that travel together into a type. [CC] [CLEAN]
- **CQ-09** MUST: No hidden side effects. A routine does what its name says and nothing a caller would not expect.
  [CC] [CLEAN]
- **CQ-10** SHOULD: Prefer guard clauses to deep nesting, so the normal path is easy to find. [CC]
- **CQ-11** SHOULD: Keep routines small. Split a routine that mixes setup, validation, computation and side
  effects. [CC] [CLEAN]

## Data and control flow

- **CQ-12** SHOULD: Keep each variable's scope as small as possible and declare it close to its first use. [CC]
  [CLEAN]
- **CQ-13** SHOULD: Choose types that make invalid values hard to represent: an enum for a closed set, a value type
  instead of a bare primitive for a domain value with a unit or a rule. [CC] [CLEAN]
- **CQ-14** SHOULD: Replace a complex boolean expression with a well-named predicate. Prefer positive conditions.
  [CC] [CLEAN]
- **CQ-15** SHOULD: No clever one-liner that hides the logic. Clarity beats brevity. [CC]

## Errors and defensive programming

- **CQ-16** MUST: Validate every input that crosses a trust boundary (user, network, file, another service). [CC]
- **CQ-17** MUST: Never continue from an impossible state. Fail fast with a message that helps diagnosis. [CC] [PP]
- **CQ-18** SHOULD: Use the error mechanism (exceptions, error values) for exceptional problems, not for normal
  control flow. [PP]
- **CQ-19** SHOULD: Handle an error at the level that can act on it, and keep error handling from burying the
  normal path. [CC]
- **CQ-20** MUST: Release every resource you acquire (file, connection, lock, transaction), on the error path too,
  with the language's scoped construct. [PP]

## Comments

- **CQ-21** SHOULD: Say it in code first (names, structure). Comment only intent, rationale, contracts, warnings and
  facts the code cannot show. [CC] [CLEAN]
- **CQ-22** MUST: Keep comments true. Update or delete a comment when the code it describes changes. [CC]

## Design at the code level

- **CQ-23** MUST: Do not repeat knowledge. Each rule, value or algorithm has one authoritative place (DRY). [PP] [CC]
- **CQ-24** SHOULD: Talk to close collaborators only (Law of Demeter). Avoid chains such as `a.b().c().d()` that
  reach through objects. [PP] [CLEAN]
- **CQ-25** SHOULD: Keep unrelated things independent: a change in one module does not force changes in unrelated
  modules (orthogonality). [PP]
- **CQ-26** SHOULD: Inject dependencies instead of creating them inside business logic. No hidden global state.
  [CLEAN]
- **CQ-27** SHOULD: Classes and modules are small and cohesive. No class that mixes persistence, formatting,
  business logic and integration. [CC] [CLEAN]
- **CQ-28** SHOULD: Prefer polymorphism or a validated table or map to a long repeated if/switch chain when the
  mapping is stable. [CLEAN] [CC]

## Change discipline

- **CQ-29** SHOULD: Keep refactoring and behaviour changes in separate commits when that eases the review. [CC]
- **CQ-30** MUST: Reproduce a bug with a failing test before fixing it (root cause first: AG-26). [CC] [PP]
- **CQ-31** SHOULD: Do not optimise without a measured need. Measure before and after. [CC]
- **CQ-32** MUST: Do not program by coincidence: never keep code, generated or copied, that you do not understand.
  [PP]

## Tests

- **CQ-33** MUST: Tests are fast, independent, repeatable and readable, and each test checks one behaviour. [CLEAN]
- **CQ-34** SHOULD: Test normal, boundary and invalid inputs. [CC]
