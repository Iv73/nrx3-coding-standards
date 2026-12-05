---
name: architecture-design
description: NRX3 standards, level 3. Architecture and design principles (SOLID, coupling, boundaries, testability, design patterns, ADRs). Use before designing a feature, adding a module, service, class hierarchy, interface or abstraction, choosing a design pattern, or splitting code across layers, and when reviewing a design.
---

# NRX3 standards, level 3: architecture and design principles

Level 1 (code quality) and level 2 (language rules) load on their own when you touch code. This skill covers the
decisions above a single function: how responsibilities, modules and dependencies are arranged.

MUST and SHOULD mean the same as in `.claude/rules/nrx3-standards/code-quality.md`. Sources are in
`.claude/nrx3-standards/SOURCES.md`; `[NRX3]` marks a kit decision not taken from a published source.

## 0. Start from the project's decisions

- **AR-00** MUST: Before designing, read the project's accepted decisions that touch the area: ADRs, the vault
  module note (NRX3 `module-context` skill when the project has it). An accepted decision wins over every rule
  below. If a rule below argues against an accepted decision, raise it with the product owner; do not override
  it. [NRX3]

## 1. SOLID [SOLID]

- **AR-01** SHOULD: **Single responsibility.** A class or module has one reason to change. When you can name two
  unrelated reasons, split it.
- **AR-02** SHOULD: **Open/closed.** Add behaviour by adding code (a new implementation, a new handler), not by
  editing a growing conditional in existing code, where the variation is expected to recur.
- **AR-03** MUST: **Liskov substitution.** A subtype must work wherever its base type is used, with no surprise:
  no stronger preconditions, no weaker guarantees, no "not supported" overrides.
- **AR-04** SHOULD: **Interface segregation.** No client depends on methods it does not use. Prefer several small
  interfaces shaped by their callers to one general interface.
- **AR-05** SHOULD: **Dependency inversion.** Business rules do not depend on infrastructure details (database,
  framework, network). Both depend on an abstraction owned by the business side.

## 2. Coupling and boundaries

- **AR-06** SHOULD: Minimise coupling between modules. A module talks to its direct collaborators, not to the
  internals of their collaborators (Law of Demeter). [PP]
- **AR-07** SHOULD: Keep views separate from models: presentation code (UI components, controllers, endpoints) holds
  no business rules. [PP] [ANGULAR]
- **AR-08** SHOULD: Keep concurrency code (threads, goroutines, async coordination) separate from business logic.
  [CLEAN]
- **AR-09** SHOULD: Put third-party services and vendor libraries behind a boundary you own, so a decision about
  them can be reversed ("there are no final decisions"). [PP]
- **AR-10** SHOULD: Keep configurable data at high levels and pass it down. Configure, don't integrate: values that
  change between environments live in configuration, not in code. [CLEAN] [PP]
- **AR-11** SHOULD: Avoid over-configurability: do not make something configurable before someone needs it.
  [CLEAN]

## 3. Abstractions and patterns

- **AR-12** SHOULD: Create an interface, trait or abstract type only for a present need (two implementations, a test
  double at a boundary, generic code), not "for later". This is the Go and Rust guides' explicit position, and it
  balances AR-02. [GO-DEC] [RUST]
- **AR-13** SHOULD: Name abstractions after the behaviour they provide, not after a pattern ("service",
  "repository", "manager") unless the project's ADRs set that vocabulary. [GO-DEC]
- **AR-14** SHOULD: Use a named design pattern only when it solves a problem the code has now. Say which pattern
  and why in the pull request, so the reviewer can judge the fit. [NRX3]
- **AR-15** SHOULD: Prefer polymorphism over type-switching conditionals when the set of variants grows. [CLEAN]
- **AR-16** SHOULD: Abstractions live longer than details: put the stable concept in code and the volatile detail
  in data or configuration. [PP]

## 4. Testability

- **AR-17** MUST: Design to test. Business rules can be tested without a database, a network or a UI: they receive
  their dependencies (injection, parameters), they do not reach for them. [PP] [CLEAN]
- **AR-18** SHOULD: A dependency that depends on time, randomness or the environment is injected, so tests control
  it. [NRX3]

## 5. Recording decisions

- **AR-19** MUST: A design choice that is costly to reverse, or that other modules must follow, is proposed as an
  ADR to the product owner before it spreads in code. Agents never accept an ADR themselves. [ADR] [NRX3]

## How to apply it

1. Read the decisions that touch the area (AR-00).
2. List the responsibilities involved and where each one will live.
3. Check the plan against AR-01 to AR-18 and write the deviations down with their reasons.
4. If a new decision is needed (AR-19), stop and propose it; do not build on an unaccepted decision.
5. In the pull request, add a short **Design** section: responsibilities, boundaries, patterns used and why.

The reviewer checks the same rules with `.claude/nrx3-standards/review/architecture-rev.md`.
