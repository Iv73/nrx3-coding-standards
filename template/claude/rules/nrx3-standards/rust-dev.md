---
paths:
  - "**/*.rs"
---

# NRX3 standards, level 2: Rust (developer)

Applies to every `.rs` file, on top of `code-quality.md`. MUST and SHOULD as defined there; sources in
`.claude/nrx3-standards/SOURCES.md`. Main source: Google's Rust Style Guide [RUST], which tells you to follow the
official Rust Style Guide and Rust API Guidelines where it does not say otherwise. Rules marked for Chromium, Fuchsia
or Android in that guide are left out.

**Library or application?** Several API rules apply to library code (used by other teams) and are relaxed for
application code; the guide says so rule by rule, and so does this file. [RUST]

**Tool-enforced, do not do by hand:** `rustfmt` formatting (the hook runs it after each edit) and Clippy with
warnings as errors (run before you stop).

## Organization and imports

- **RS-01** MUST: Format with `rustfmt`. Opt out with `#[rustfmt::skip]` only for the guide's cases (deliberate manual
  alignment, for example). [RUST]
- **RS-02** SHOULD: Name a leaf module and its file after its primary item (`mod foo`, `foo.rs` for `Foo`). Non-leaf
  modules hold module declarations and re-exports only, no API implementations. [RUST]
- **RS-03** MUST: No glob imports (`use foo::*`), except the guide's exceptions: `use super::*` in inline modules,
  `use Enum::*` in code that mainly handles that enum, `pub use submodule::*` in non-leaf modules. [RUST]
- **RS-04** SHOULD: A `use` statement imports from one module (no nested `::` inside braces). [RUST]
- **RS-05** SHOULD: Call top-level functions of another module through the module (`modulename::function()`); import
  types and traits and use them unqualified (`Regex`, not `regex::Regex`); import a trait inside the function body
  unless it is used throughout the file. [RUST]

## Ownership, inputs and outputs

- **RS-06** SHOULD: Prefer unique ownership and borrowing to `Rc` and `Arc`; use them only when the alternative
  structure would be much more complex. [RUST]
- **RS-07** MUST: Do not use `.clone()` as a substitute for borrowing; clone only when you need a real copy. [RUST]
- **RS-08** SHOULD: For borrowed immutable data, accept the most flexible reference (`&str`, `&[T]`), not a reference
  to a container or smart pointer (`&String`, `&Vec<T>`, `&Box<T>`). [RUST]
- **RS-09** SHOULD: Library code returns iterators rather than `Vec<T>` where possible and accepts
  `impl IntoIterator` when it only iterates; application code may use `Vec<T>` and slices when simpler. [RUST]
- **RS-10** SHOULD: Use an `enum` parameter rather than a `bool` when the meaning of the flag is not obvious at the
  call site. [RUST]
- **RS-11** MUST: Report errors with the mechanism that fits the contract: `Option` for simple, obvious failures;
  `Result` for recoverable failures the caller must understand; `panic!` only for bugs and violated invariants.
  [RUST]

## Types and traits

- **RS-12** SHOULD: Use a newtype rather than a type alias when the type has a distinct meaning, deserves its own
  API, may change its underlying type later, or is easy to mix up with another (`Day`, `Month`). Use named fields
  rather than tuples or tuple structs (except newtypes). [RUST]
- **RS-13** SHOULD: Implement the standard trait that matches a method's purpose (`FromStr`, not
  `fn from_str`); use `#[derive]` whenever it can replace a manual impl. [RUST]
- **RS-14** SHOULD: Define a trait only to enable generic code, to accept or return `impl Trait` / `dyn Trait`, or for
  an extension trait; otherwise use an inherent `impl`. Never use traits just to organize code. In libraries,
  accept generics (`impl Trait`) rather than `dyn Trait` unless the guide's exceptions apply. [RUST]
- **RS-15** SHOULD: Option structs ("bag of options") implement `Default`. Extension traits end in `Ext`. [RUST]
- **RS-16** SHOULD: Public enums and structs with public fields used by other teams are `#[non_exhaustive]`; when
  matching a `#[non_exhaustive]` enum, list the variants you know. [RUST]
- **RS-17** SHOULD: `#[must_use]` on functions whose result must not be ignored (pure functions included) and on the
  types they return. [RUST]

## Naming

- **RS-18** SHOULD: Follow standard library naming for methods. Constructors: `new()`, `new_with_foo()`, `try_new()`
  when it returns a `Result`. Getters: `foo()` and `foo_mut()`, no `get_` prefix. If you implement `len()`, implement
  `is_empty()`. [RUST]
- **RS-19** SHOULD: Descriptive lifetime names (except for generic abstractions); short generic parameter names
  that hint at the kind of thing. No abbreviations outsiders would not know. [RUST]

## Safety and robustness

- **RS-20** MUST: No `unsafe` unless safe code cannot do it. Then: isolate it behind a safe abstraction, document it
  with a `# Safety` section, put a `SAFETY:` comment above each `unsafe` block, and justify it (with benchmarks if
  the reason is performance). [RUST]
- **RS-21** MUST: No unstable features. [RUST]
- **RS-22** MUST: Never reach inside a poisoned mutex. [RUST]
- **RS-23** MUST: Do not call `panic::catch_unwind`. Do not run code before `main()` (no `ctor`-style crates). Do not
  access `#[doc(hidden)]` items you do not own. [RUST]
- **RS-24** SHOULD: Prefer pattern matching to check-then-`unwrap`. When a panic is required by an invariant, use
  `expect("why this holds")`, not `unwrap()`. Give assertions a context message. [RUST]

## Readability

- **RS-25** SHOULD: Add explicit types where a reader familiar with the codebase could not infer them. [RUST]
- **RS-26** SHOULD: Avoid long iterator combinator chains; never build one in a `for` loop header. Use a plain loop
  when it is clearer. [RUST]
- **RS-27** SHOULD: Use `format!` / `write!` to concatenate more than two strings or to substitute values. [RUST]
- **RS-28** SHOULD: Prefer functions, types and traits to macros; use operator overloading only for its mathematical
  or logical meaning. [RUST]
- **RS-29** SHOULD: Document public APIs (the `missing_docs` lint can help). [RUST]
