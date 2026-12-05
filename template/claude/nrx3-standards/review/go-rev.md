# Review checklist: Go (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/go-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- Errors discarded with `_` without a comment, or neither handled nor returned (GO-14, MUST).
- In-band error values (GO-16); error strings capitalized or ending with punctuation (GO-15).
- `panic` used for ordinary errors, `Must` helpers on user input (GO-19).
- `context.Context` not first, or a custom context type (GO-20).
- Goroutines with no clear exit (GO-21); copied structs containing a mutex (GO-23).
- Interfaces defined by the producer without need, or exported without reason (GO-24).
- `math/rand` used for keys or tokens (GO-29, MUST).
- Names: underscores, `Url`/`Id` casing, `Get` prefixes, repetition with the package name, `util` packages (GO-02 to
  GO-07).
- Exported names without doc comments; package comment missing or misplaced (GO-09, GO-10).
- Tests: failure messages without input/got/want, assertion libraries, `t.Fatal` from a goroutine (GO-31 to GO-33).

## Enforced by tools (do not report)

Formatting (`gofmt`) and what `go vet` reports: both run before the developer stops.
