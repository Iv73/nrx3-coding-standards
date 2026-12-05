# Review checklist: agent conduct (level 0, every change)

Rules and IDs: `.claude/rules/nrx3-standards/agent-conduct.md`. Every rule there is a MUST: a violation is blocking.
Read the project context first (`.claude/nrx3-standards/config.json`: `lifecycle`, `humanLanguages`, `workingDocs`,
`allowedHistoryNames`, `allowedHistoryPatterns`). Unlike the language checklists, this one is **not limited to the
changed lines**: search the whole repository with Grep for what the change left behind.

## What the hooks already reject (do not report unless you see one that slipped through)

Backup and temporary files, TODO / FIXME / not-implemented markers, skipped or focused tests, suppressions without a
reason, and in `pre-release` names carrying New / Old / Legacy / V2 / Temp / Backup / Deprecated or deprecation markers.
These checks look for patterns; a different spelling can slip past them, so keep an eye out.

## Check by reading and searching

- **Remnants (AG-22).** For every name, value or wording that the diff removes or renames, Grep the repository: code,
  tests, configuration, scripts, translations, documentation, working documents, diagrams. Any hit that should have
  changed is blocking.
- **Orphans (AG-16, AG-17).** What the change made useless and left in place: types, functions, components, styles,
  routes, DI registrations, configuration keys, translation keys, dependencies, fixtures, files, doc sections. Check
  indirect uses (reflection, conventions, generated code) before calling something an orphan.
- **Accumulation (AG-18, AG-19).** A new element beside an existing one doing the same job; two competing
  implementations; a corrective document next to the reference one; commented-out code.
- **Lifecycle (AG-11 to AG-14).** In `pre-release`: compatibility code, transition adapters, migrations without
  obligation, "old/new" wording, changelogs, history sections in working documents. Once `released`: the same items
  without a real obligation toward users, integrations or data; a working document whose body no longer states only
  the current truth.
- **Propagation (AG-20, AG-21).** A concept changed in one artifact but not in the others (UI label, API, data,
  documentation, translations).
- **Languages (AG-06 to AG-09).** Each artifact in the language its category is configured for; every configured
  language version of a document updated with the same content.
- **Hidden problems (AG-26).** Weakened assertions, requirements bent to fit the code, swallowed exceptions, defaults
  that hide invalid data, fake data, unjustified fallbacks, bypassed validations, partial work presented as complete.
- **Scope (AG-23 to AG-25).** Unrequested features, options or refactoring; a business or architectural decision taken
  without the human.
- **Complexity (AG-29, AG-30).** Abstractions, layers, options or dependencies with no present need; a new element
  where an equivalent existed; distinct business concepts merged because their code looked alike.
- **Working documents (AG-31).** References and Intent current and consistent with the change, each fact in one
  place, no conversation log.
- **Report (AG-34, AG-35).** The author's Definition of Done matches what the diff shows: no check claimed as done that
  the change contradicts, no "done" for a check that could not have run.
