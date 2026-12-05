---
paths:
  - "**/*.{cs,go,rs,ts,tsx,mts,cts,js,jsx,mjs,cjs,sql}"
---

# NRX3 standards, level 1: code quality (every language)

This file loads when you read or edit a code file. Apply it together with the language file for that file
(`*-dev.md` in this folder) and, for design work, the `architecture-design` skill.

- **MUST**: required. A violation blocks the review. **SHOULD**: strong default. Deviate only with a reason written
  in a code comment or in the pull request.
- Tags in brackets name the source. The full list is in `.claude/nrx3-standards/SOURCES.md`. `[NRX3]` marks a kit
  decision that is not taken from a published source.
- **Precedence when two rules conflict:** 1) the project's accepted decisions (ADRs, vault); 2) the language file;
  3) this file; 4) the style of the surrounding code. Name the conflict in the pull request.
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
- **CQ-15** MUST: No dead code, unreachable branch or commented-out code. [CC] [CLEAN]
- **CQ-16** SHOULD: No clever one-liner that hides the logic. Clarity beats brevity. [CC]

## Errors and defensive programming

- **CQ-17** MUST: Validate every input that crosses a trust boundary (user, network, file, another service). [CC]
- **CQ-18** MUST: Never swallow an error. Handle it, or add context and pass it on, or explain in a comment why
  ignoring it is safe. [CC]
- **CQ-19** MUST: Never continue from an impossible state. Fail fast with a message that helps diagnosis. [CC] [PP]
- **CQ-20** SHOULD: Use the error mechanism (exceptions, error values) for exceptional problems, not for normal
  control flow. [PP]
- **CQ-21** SHOULD: Handle an error at the level that can act on it, and keep error handling from burying the
  normal path. [CC]
- **CQ-22** MUST: Release every resource you acquire (file, connection, lock, transaction), on the error path too,
  with the language's scoped construct. [PP]

## Comments

- **CQ-23** SHOULD: Say it in code first (names, structure). Comment only intent, rationale, contracts, warnings and
  facts the code cannot show. [CC] [CLEAN]
- **CQ-24** MUST: Keep comments true. Update or delete a comment when the code it describes changes. [CC]

## Design at the code level

- **CQ-25** MUST: Do not repeat knowledge. Each rule, value or algorithm has one authoritative place (DRY). [PP] [CC]
- **CQ-26** SHOULD: Talk to close collaborators only (Law of Demeter). Avoid chains such as `a.b().c().d()` that
  reach through objects. [PP] [CLEAN]
- **CQ-27** SHOULD: Keep unrelated things independent: a change in one module does not force changes in unrelated
  modules (orthogonality). [PP]
- **CQ-28** SHOULD: Inject dependencies instead of creating them inside business logic. No hidden global state.
  [CLEAN]
- **CQ-29** SHOULD: Classes and modules are small and cohesive. No class that mixes persistence, formatting,
  business logic and integration. [CC] [CLEAN]
- **CQ-30** SHOULD: Prefer polymorphism or a validated table or map to a long repeated if/switch chain when the
  mapping is stable. [CLEAN] [CC]

## Change discipline

- **CQ-31** MUST: Leave the code you touch at least as clean as you found it, inside the scope of the task. No
  unrelated rewrites. [CLEAN] [NRX3]
- **CQ-32** SHOULD: Keep refactoring and behaviour changes in separate commits when that eases the review. [CC]
- **CQ-33** MUST: Fix the root cause, not the symptom. Reproduce a bug with a failing test before fixing it. [CC]
  [PP]
- **CQ-34** SHOULD: Do not optimise without a measured need. Measure before and after. [CC]
- **CQ-35** MUST: Do not program by coincidence: never keep code, generated or copied, that you do not understand.
  [PP]

## Tests

- **CQ-36** MUST: Tests are fast, independent, repeatable and readable, and each test checks one behaviour. [CLEAN]
- **CQ-37** SHOULD: Test normal, boundary and invalid inputs. [CC]
- **CQ-38** MUST: The work is not done until all tests run green. [PP]
