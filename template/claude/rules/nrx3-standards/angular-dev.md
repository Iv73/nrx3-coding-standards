---
paths:
  - "src/**/*.ts"
  - "src/**/*.html"
---

# NRX3 standards, level 2: Angular (developer)

Applies to the Angular application code (the installer sets the paths above for the project). Angular TypeScript also
gets `ts-js-dev.md`; this file wins where they disagree. MUST and SHOULD as defined in `code-quality.md`; sources in
`.claude/nrx3-standards/SOURCES.md`. Main source: the Angular coding style guide [ANGULAR], which itself sends
TypeScript questions to Google's TS guide. Its own rule: when a recommendation contradicts the style of a file, keep
the file consistent.

**Tool-enforced:** ESLint with angular-eslint (`ng add angular-eslint`), formatting with the project's formatter.

## Naming and files

- **NG-01** MUST: Separate words in file names with hyphens; the file name matches the main TypeScript identifier
  (`UserProfile` → `user-profile.ts`). [ANGULAR]
- **NG-02** MUST: Unit tests sit next to the code, same name ending in `.spec.ts`. No shared `tests` folder for
  unrelated tests. [ANGULAR]
- **NG-03** SHOULD: A component's TypeScript, template and style files share one base name
  (`user-profile.ts`, `.html`, `.css`); extra style files add a descriptive word. [ANGULAR]
- **NG-04** SHOULD: No generic file names (`helpers.ts`, `utils.ts`, `common.ts`); if code has no common theme, split
  it. [ANGULAR]

## Project structure

- **NG-05** MUST: All UI code (TypeScript, HTML, styles) lives under `src`; the application bootstraps from
  `src/main.ts`. [ANGULAR]
- **NG-06** SHOULD: Organize folders by feature area, not by code type (no `components/`, `services/`,
  `directives/` folders). Split a folder that grows hard to navigate. [ANGULAR]
- **NG-07** SHOULD: One concept per file, usually one component, directive or service; prefer smaller files when in
  doubt. [ANGULAR]

## Dependency injection

- **NG-08** SHOULD: Use the `inject()` function rather than constructor parameter injection. [ANGULAR]

## Components and directives

- **NG-09** SHOULD: Choose selectors, input names and output names as the Angular components guide says; directives
  use the same application prefix as components, with camelCase attribute selectors (`[mrTooltip]`). [ANGULAR]
- **NG-10** SHOULD: Group Angular-specific properties (injected dependencies, inputs, outputs, queries) near the top
  of the class, before methods. [ANGULAR]
- **NG-11** MUST: Components and directives stay focused on presentation. Move logic that makes sense without the UI
  (validation rules, data transformations) to separate functions, classes or services. [ANGULAR]
- **NG-12** SHOULD: Keep template expressions simple; move complex logic to TypeScript (typically a `computed`).
  [ANGULAR]
- **NG-13** SHOULD: Members used only by the template are `protected`, not public. [ANGULAR]
- **NG-14** MUST: Properties initialized by Angular (`input`, `model`, `output`, queries) are `readonly`. With
  decorator APIs, this applies to outputs and queries, not to `@Input`. [ANGULAR]
- **NG-15** SHOULD: Use `class` and `style` bindings rather than `NgClass` and `NgStyle`. [ANGULAR]
- **NG-16** SHOULD: Name event handlers for what they do (`saveUserData()`), not for the event (`handleClick()`),
  except for genuinely complex key handling that dispatches to well-named methods. [ANGULAR]
- **NG-17** SHOULD: Keep lifecycle hooks short: they call well-named methods. Implement the lifecycle interface
  (`implements OnInit`) for every hook you use. [ANGULAR]
