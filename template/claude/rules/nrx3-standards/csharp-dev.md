---
paths:
  - "**/*.cs"
---

# NRX3 standards, level 2: C# (developer)

Applies to every `.cs` file, on top of `code-quality.md`. MUST and SHOULD as defined there; sources in
`.claude/nrx3-standards/SOURCES.md`. Main sources: Microsoft's C# coding conventions [MS-CONV] and identifier naming
conventions [MS-NAMES].

**Tool-enforced, do not do by hand:** layout and whitespace (four spaces, Allman braces, one statement and one
declaration per line, blank line between members), using placement, namespace style and naming rules come from
`.editorconfig` and `dotnet format`. The hooks run them. If the project has no `.editorconfig`, the installer adds one
based on the `dotnet/docs` file.

## Language

- **CS-01** SHOULD: Use the modern features of the project's C# version; avoid outdated constructs. [MS-CONV]
- **CS-02** MUST: Catch only exceptions you can handle. Never catch `System.Exception` without an exception filter.
  [MS-CONV]
- **CS-03** SHOULD: Throw specific exception types with messages that help the caller. [MS-CONV]
- **CS-04** SHOULD: Use `async` / `await` for I/O-bound work. Watch for deadlocks and use `ConfigureAwait` where
  appropriate. [MS-CONV]
- **CS-05** SHOULD: Use LINQ for collection manipulation when it reads better than a loop. [MS-CONV]
- **CS-06** SHOULD: Use language keywords (`string`, `int`, `nint`), not runtime type names (`String`, `Int32`).
  [MS-CONV]
- **CS-07** SHOULD: Use `int` rather than unsigned types unless the API is about unsigned values. [MS-CONV]
- **CS-08** SHOULD: Use `var` only when the type is obvious from the right side: a `new` expression, an explicit cast
  or a literal. Do not infer from a method name. Use an explicit type in `foreach`; use `var` for LINQ query results
  and `for` loop counters. [MS-CONV]
- **CS-09** SHOULD: Never use `var` in place of `dynamic`. Do not put the type in a variable name; the name carries
  the meaning. [MS-CONV]
- **CS-10** MUST: Use `&&` and `||`, not `&` and `|`, for boolean conditions (short-circuit evaluation). [MS-CONV]
- **CS-11** SHOULD: Prefer a `using` declaration (no braces) to a `try`/`finally` whose `finally` only calls
  `Dispose`. [MS-CONV]
- **CS-12** SHOULD: Strings: interpolation for short concatenation, `StringBuilder` when appending in loops, raw
  string literals rather than escape sequences or verbatim strings, expression-based interpolation rather than
  positional. [MS-CONV]
- **CS-13** SHOULD: Use `required` properties rather than constructors to force initialization of property values.
  [MS-CONV]
- **CS-14** SHOULD: Use collection expressions to initialize collections. [MS-CONV]
- **CS-15** SHOULD: Use `Func<>` and `Action<>` rather than declaring new delegate types. [MS-CONV]
- **CS-16** SHOULD: Use the concise `new()` form when the variable type matches the object type, and object
  initializers to set properties. [MS-CONV]
- **CS-17** SHOULD: Use a lambda for an event handler you never need to remove. [MS-CONV]
- **CS-18** MUST: Call a static member through the class that declares it. Never qualify a base-class static member
  with a derived class name. [MS-CONV]
- **CS-19** SHOULD: LINQ queries: meaningful query variable names; Pascal-case aliases for anonymous type members;
  rename ambiguous result properties (`CustomerName`, not `Name`); `where` before other clauses; several `from`
  clauses rather than `join` to reach inner collections. [MS-CONV]
- **CS-20** SHOULD: Use file-scoped namespace declarations. [MS-CONV]
- **CS-21** MUST: Put `using` directives outside the namespace declaration (inside, name resolution changes when a
  dependency adds a matching namespace). [MS-CONV]
- **CS-22** SHOULD: Use parentheses to make the clauses of an expression apparent. [MS-CONV]

## Names

- **CS-23** MUST: PascalCase for types, namespaces, public members, methods and local functions, and for all
  constants (fields and locals, including private and internal). [MS-NAMES]
- **CS-24** MUST: Interfaces start with `I`; attribute types end with `Attribute`. [MS-NAMES]
- **CS-25** MUST: camelCase for parameters and local variables. Private and internal instance fields: `_camelCase`.
  Private and internal static fields: `s_camelCase`; thread-static: `t_camelCase`. [MS-NAMES]
- **CS-26** SHOULD: Primary constructor parameters: PascalCase on records (they become public properties), camelCase
  on classes and structs. [MS-NAMES] [MS-CONV]
- **CS-27** SHOULD: Enum types: singular noun, plural for `[Flags]` enums. [MS-NAMES]
- **CS-28** MUST: No identifier contains two consecutive underscores (reserved for the compiler). [MS-NAMES]
- **CS-29** SHOULD: Descriptive names, clarity over brevity. No abbreviations except widely known ones. No
  single-letter names except simple loop counters. [MS-NAMES]
- **CS-30** SHOULD: Generic type parameters: descriptive and prefixed with `T` (`TSession`), or plain `T` when one
  self-explanatory parameter. [MS-NAMES]
- **CS-31** SHOULD: Namespaces are meaningful, in reverse domain notation; assembly names state the assembly's
  purpose. [MS-NAMES]

## Comments

- **CS-32** SHOULD: XML doc comments on public members (and on classes, methods and fields whose purpose needs
  describing). [MS-CONV]
- **CS-33** SHOULD: `//` comments for short explanations, on their own line, starting with a capital letter and
  ending with a period, one space after `//`. [MS-CONV]

## Security

- **CS-34** MUST: Follow Microsoft's .NET Secure Coding Guidelines. Database access is parameterized (`tsql-dev.md`
  TSQL-12, `postgresql-dev.md` PG-16). [MS-CONV] [MS-SQLINJ] [PG-PLPGSQL]

## Not covered by the sources

The sources give no rule on nullable reference types, logging, dependency injection containers or project layout.
Treat these as project decisions (ADRs); do not invent a rule.
