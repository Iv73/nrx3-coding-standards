# Review checklist: architecture and design (level 3)

Rules and IDs: `.claude/skills/architecture-design/SKILL.md`. Use this checklist when the change adds or reshapes
modules, services, interfaces, class hierarchies or layers. Severity: MUST is blocking, SHOULD without a written
reason is non-blocking.

- The change respects the accepted decisions (ADRs, vault) of the area (AR-00). A conflict is blocking and goes to the
  product owner, not to the author's judgement.
- A class or module that gained a second, unrelated reason to change (AR-01).
- A subtype that breaks its base type's contract: "not supported" overrides, stronger preconditions (AR-03, MUST).
- Business code that now depends directly on infrastructure: database, framework, HTTP client (AR-05, AR-17).
- Presentation code (component, controller, endpoint) that now holds business rules (AR-07).
- A new abstraction (interface, trait, base class) with a single implementation and no test or boundary need
  (AR-12). A pattern used without a stated reason in the pull request (AR-14).
- Time, randomness or environment read directly inside business logic (AR-18).
- A decision costly to reverse, or that other modules must follow, built without an accepted ADR (AR-19, MUST).
- The pull request has a **Design** section when the change is structural.
