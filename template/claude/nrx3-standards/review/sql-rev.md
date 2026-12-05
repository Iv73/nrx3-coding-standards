# Review checklist: SQL / T-SQL (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/sql-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- **Injection first.** Every `EXEC`, `EXECUTE` and `sp_executesql` in the change: input concatenated into SQL is
  blocking; identifiers must go through `QUOTENAME()` with buffers large enough (SQL-12, SQL-17). The same applies to
  SQL built in application code.
- Inputs validated before use (SQL-13).
- Objects not schema-qualified (SQL-01); procedures named `sp_...` (SQL-02).
- `SELECT *` (SQL-05); more rows or columns than needed (SQL-06).
- Functions wrapped around columns in `WHERE` / `JOIN` (SQL-07); `UNION` where `UNION ALL` would do (SQL-08).
- `NULL` handling that changes results silently (SQL-10).
- Missing explicit transaction for changes that must be atomic, or long transactions (SQL-14).
- Error handling without `TRY...CATCH` (SQL-15).
- Schema changes outside the migration tool (SQL-18).

## Enforced by tools (do not report)

Layout, keyword case and the rules enabled in `.sqlfluff`: `sqlfluff lint` runs before the developer stops.
