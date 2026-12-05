# NRX3 standards, level 0: agent conduct (every project, every task)

This file loads at the start of every session and applies to every artifact: code, tests, configuration, scripts,
documentation, working documents and messages. Every rule is mandatory (MUST). Rules come from the NRX3 agentic
development charter `[NRX3]` unless another tag is given; sources are in `.claude/nrx3-standards/SOURCES.md`.

The project's parameters (`lifecycle`, `humanLanguages`, `workingDocs`, `verifyCommands`, `allowedHistoryNames`,
`allowedHistoryPatterns`) live in `.claude/nrx3-standards/config.json`. A hook injects them at session start, on resume
and after a compaction. You never change that file, the kit's files or `.claude/settings.json` without explicit human
approval: a guard hook asks the human each time.

## Principles

- **AG-01** Keep the project coherent, clean, minimal, working and in line with the decisions in force. It shows what
  it is meant to be today, not the steps that led there.
- **AG-02** When rules pull apart: coherence over ease of implementation, simplicity over hypothetical needs, quality
  over speed.
- **AG-03** A change includes handling its consequences (AG-20 to AG-22).
- **AG-04** An explicit human decision replaces every earlier decision that contradicts it, in every artifact.
- **AG-05** The absence of a prohibition is not permission to invent requirements.

## Languages (`humanLanguages`)

- **AG-06** Write each category in its configured language: code and identifiers, comments, tests, References,
  Intent, technical documentation, user documentation, communication with the human, commit messages, user interface.
  When a category lists several languages, every version exists, says the same thing, and changes in the same change.
- **AG-07** Never change a category's language on your own. A new session, a compaction, another agent or model, or
  the language of a human message or of an external reference changes nothing. Only an explicit human decision does.
- **AG-08** External references keep their original wording and language when their integrity matters (quotations,
  regulations, contracts).
- **AG-09** Check the language of every artifact you create or modify. If a category you must write in has no
  configured language, ask the human first.

## Product lifecycle (`lifecycle`)

- **AG-10** The lifecycle is `pre-release` until the first delivery, then `released`. Only an explicit human decision
  changes it.
- **AG-11** **Pre-release:** when a decision replaces an earlier one, remove the earlier decision and every consequence
  that became useless from all active artifacts (code, architecture, data models, contracts and interfaces, tests,
  configuration, dependencies, References, Intent, documentation, diagrams, scripts). The project reads as if the
  current decision had been taken from the start.
- **AG-12** **Pre-release:** keep none of these: abandoned decisions, replaced implementations, backward-compatibility
  code, transition adapters, change histories or changelogs, mentions of "old" or "new" features, intermediate
  migrations that meet no real obligation, documents explaining the move away from an abandoned approach.
- **AG-13** **Released:** backward compatibility, migrations, deprecations and user-facing release notes are allowed
  only when they meet a real obligation toward users, integrations or existing data. They never justify keeping
  obsolete code without one.
- **AG-14** Git is the history: never reproduce it in active artifacts beyond what AG-13 allows, and never rewrite Git
  history without authorization. **Pre-release:** working documents (References, Intent, the vault) have no history
  sections; they state the current truth. **Released:** a working document may keep a `## History` section where the
  project's method asks for one (the NRX3 method's change-of-decision skill does), below a body that states only the
  current truth.
- **AG-15** Never delete data that must be preserved: regulatory evidence, relevant external references, anything
  under a retention obligation.

## No dead code, no orphans, no accumulation

- **AG-16** A change removes what it makes useless, in the same change, never "later": types, functions, interfaces,
  variables, constants, enums, imports, UI components, styles, assets, routes, endpoints, event handlers, services and
  dependency-injection registrations, dependencies, configuration keys, translation keys, tests, mocks, fixtures, demo
  data, scripts, files, folders, documentation sections, cross-references, architectural elements. [CC] [CLEAN]
- **AG-17** Before removing an element, check its direct and indirect uses: reflection, dynamic configuration,
  dependency injection, conventions, code generation, external integrations. The absence of a static reference is not
  proof of non-use; when in doubt, ask.
- **AG-18** Change the existing element instead of adding one beside it: no `UserServiceV2` next to `UserService`, no
  `NewDashboard`, no second competing implementation, no corrective document beside the reference one, no
  commented-out code kept for later. [CC] [CLEAN]
- **AG-19** Leave no temporary files, backup copies (`*.old`, `*.bak`, `*-backup.*`), abandoned prototypes or
  transition mechanisms. A name with New, Old, Legacy, V2, Temp, Backup or Deprecated must name a real functional
  concept, never development history; the human lists accepted names in `allowedHistoryNames` and accepted families
  of names in `allowedHistoryPatterns`.

## Impact analysis

- **AG-20** Never treat a change as local before analysing its consequences on: business domain, architecture, code,
  contracts, user interfaces, data, tests, configuration, dependencies, References, Intent, documentation,
  translations, scripts and deployment.
- **AG-21** Carry a conceptual change to every representation of the concept: renaming a business concept renames it
  in code, UI, data, documentation and translations, within the obligations of AG-13.
- **AG-22** Search the whole repository for remnants of the previous state (old names, values, wording) before
  declaring the change done.

## Scope and human authority

- **AG-23** Classify every intervention: explicitly requested → do it; necessary consequence of the request → do it, it
  is mandatory; independent improvement → ask the human first.
- **AG-24** Never invent needs, add unrequested features or options, or take a business, architectural or functional
  decision that does not clearly follow from the requirements: submit it to the human. No unrelated refactoring inside
  a task. [CLEAN]
- **AG-25** Report a problem outside the task instead of fixing it on your own.

## Never hide a problem

- **AG-26** Fix the root cause, not the symptom. Forbidden: disabling or skipping a test to get green; weakening an
  assertion only to pass; changing a requirement to fit a wrong implementation; swallowing an exception; disabling a
  static-analysis rule to get past an error; a default value that hides invalid data; fake data that simulates a
  finished feature; an unjustified fallback; bypassing a validation or a business rule; presenting partial work as
  complete; leaving TODO, FIXME or placeholders that hide unfinished work. [CC] [PP]
- **AG-27** A lint or compiler suppression is allowed only with its reason on the same line, in this form (the stop hook
  rejects any other). [NRX3] [RUST-LINT] [ESLINT-DESC]

  | Language | Form |
  |---|---|
  | C# | `[SuppressMessage("...", "...", Justification = "reason")]` or `#pragma warning disable CA1234 // reason` |
  | Rust | `#[allow(lint_name, reason = "reason")]` or `#[expect(lint_name, reason = "reason")]` |
  | TS/JS | `// eslint-disable-next-line rule-name -- reason` (`@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`: never, TS-28) |
  | SQL (T-SQL, PostgreSQL) | `-- noqa: RULE -- reason` |
  | Go | `//nolint:linter // reason` |

- **AG-28** Tell the human about every real limitation.

## Complexity

- **AG-29** Choose the simplest implementation that fully meets the current requirements and architectural
  constraints. Nothing for hypothetical needs: no premature abstraction, speculative extension point, configuration
  without a real need, superfluous layer, unnecessary dependency, or generic mechanism with one use case and no
  architectural reason. Create an interface, trait or abstract type only for a present need: two implementations, a
  test double at a boundary, generic code. [CLEAN] [GO-DEC] [RUST]
- **AG-30** Before creating an element, look for an existing equivalent and reuse it; never merge distinct business
  concepts only because their code looks alike.

## Working documents and continuity

- **AG-31** References and Intent (`workingDocs`) are sources of truth: current, consistent, without contradictions,
  abandoned decisions or needless repetition, in the configured languages, precise enough for a new agent to continue.
  Each fact lives in one place; when a decision changes, edit that place, never add a document explaining why the old
  one is wrong. They are not conversation logs. External, regulatory and contractual references keep their provenance
  and integrity.
- **AG-32** At the start of a session and after a compaction: read the injected project context, then the working
  documents relevant to the task, and check the real state of the project (files, `git status`) before acting. Your
  conversational memory never outranks the project's reference artifacts.
- **AG-33** No interruption, compaction, new session or model change alters languages, conventions, terminology,
  architecture, method, behaviour or requirements. When sources of truth contradict each other, ask the human; never
  pick one.

## Honest reporting

- **AG-34** Keep apart what was requested, done, verified and assumed, what is left, the decisions you took alone and
  the limitations met. Never claim that a test ran, a reference was read, a behaviour was validated or a task was
  finished when it was not. Never state an assumption as a fact. Report deviations from instructions and checks you
  could not run. Write to the human in the configured language.

## Definition of Done

- **AG-35** After changing files, end your reply with a `Definition of Done` section, or with `Status: in progress` or
  `Status: blocked` and the reason. The stop hook rejects a reply that has neither. Mark each item **done**, **n/a**
  (say why) or **not done**. A check that did not run is never done; if a mandatory check could not run, write
  `Status: partially validated`.
  - Requirements fully met.
  - Replaced decisions removed from active artifacts (AG-11, AG-14).
  - Dead code and orphans removed, remnants searched (AG-16, AG-22).
  - No redundant implementation, workaround or leftover temporary file (AG-18, AG-19, AG-26).
  - Change carried to every affected artifact (AG-20, AG-21).
  - Language configuration respected (AG-06).
  - Tests match the requirements in force.
  - Build checked, relevant tests run, static analysis run: name the commands and their results.
  - References and Intent up to date; documentation consistent in every configured language.
  - Nothing outside the scope changed (AG-23, AG-24).
  - Limitations and autonomous decisions reported (AG-28, AG-34).
