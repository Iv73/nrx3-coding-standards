# Review checklist: PostgreSQL (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/postgresql-dev.md`. Also apply `code-quality-rev.md` and
`agent-conduct-rev.md`.

## Check by reading

- **Injection first.** Every dynamic `EXECUTE` in the change, and SQL built in application code: input concatenated
  into SQL is blocking; values go through `USING` or bind parameters, identifiers through `format('%I')` or
  `quote_ident()` (PG-16, PG-19).
- `SECURITY DEFINER` functions without `SET search_path = <trusted schemas>, pg_temp` (PG-17).
- Code that depends on a `search_path` including writable schemas; `CREATE` granted on `public` (PG-02, PG-03).
- Quoted or mixed-case identifiers (PG-01).
- Instants stored as `timestamp` without time zone, `timetz`, `CURRENT_TIME` (PG-04); `timestamp(0)` used to truncate
  (PG-05).
- `char(n)`, `varchar(n)` without a domain reason, `money`, `serial` (PG-06 to PG-08).
- `NOT IN (subquery)`, `BETWEEN` on timestamps, `'+HH:mm'` time zone names (PG-09 to PG-11).
- New foreign keys without an index on the referencing columns where the referenced rows change (PG-12).
- `CREATE RULE`, table inheritance, temporary tables in frequently run code (PG-13 to PG-15).
- `EXCEPTION` blocks without need, or that swallow errors (PG-18).
- Schema changes outside the migration tool (PG-20); `SQL_ASCII`, `trust` over TCP/IP, `psql -W` in scripts (PG-21 to
  PG-23).

## Enforced by tools (do not report)

Layout, keyword case and the rules enabled in `.sqlfluff` (dialect `postgres`): `sqlfluff lint` runs before the
developer stops.
