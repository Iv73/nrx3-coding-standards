# Review checklist: C# (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/csharp-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- `catch (Exception)` without a filter, or catch blocks that cannot handle what they catch (CS-02).
- Generic exceptions thrown where a specific type exists (CS-03).
- Blocking on async code (`.Result`, `.Wait()`), missing `await`, deadlock risks (CS-04).
- `&` or `|` used in boolean conditions (CS-10).
- `var` where the type is not obvious from the right side, `var` in `foreach` (CS-08, CS-09).
- Static members called through a derived class (CS-18).
- `using` directives inside a namespace (CS-21).
- Naming against CS-23 to CS-31 when `.editorconfig` severities do not already flag it.
- Public members without XML doc comments (CS-32).
- Database access built by string concatenation, any secure-coding concern (CS-34, MUST).

## Enforced by tools (do not report)

Whitespace, braces, indentation, one statement per line, using placement and namespace style, and the naming rules
set to `warning` or `error` in `.editorconfig`: `dotnet format --verify-no-changes` runs before the developer stops.
