# Review checklist: Angular (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/angular-dev.md`. Also apply `ts-js-rev.md` and `code-quality-rev.md`.

## Check by reading

- Business logic inside components or directives instead of separate functions, classes or services (NG-11, MUST).
- Complex logic in templates instead of TypeScript (NG-12).
- Members used only by the template left `public` (NG-13); Angular-initialized properties not `readonly` (NG-14).
- Constructor injection where `inject()` is the project's style (NG-08).
- `NgClass` / `NgStyle` instead of `class` / `style` bindings (NG-15).
- Event handlers named after the event (`handleClick`) (NG-16).
- Long lifecycle hooks; hooks without their interface (NG-17).
- Files: hyphenated names matching the identifier, `.spec.ts` beside the code, no generic names, folders by
  feature (NG-01 to NG-07).

## Enforced by tools (do not report)

What angular-eslint reports for TypeScript and templates: ESLint runs before the developer stops.
