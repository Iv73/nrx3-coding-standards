# Review checklist: SQL Server / T-SQL (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/tsql-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading

- **Injection first.** Every `EXEC`, `EXECUTE` and `sp_executesql` in the change: input concatenated into SQL is
  blocking; identifiers must go through `QUOTENAME()` with buffers large enough (TSQL-12, TSQL-17). The same applies to
  SQL built in application code.
- Inputs validated before use (TSQL-13).
- Objects not schema-qualified (TSQL-01); procedures named `sp_...` (TSQL-02).
- `SELECT *` (TSQL-05); more rows or columns than needed (TSQL-06).
- Functions wrapped around columns in `WHERE` / `JOIN` (TSQL-07); `UNION` where `UNION ALL` would do (TSQL-08).
- `NULL` handling that changes results silently (TSQL-10).
- Missing explicit transaction for changes that must be atomic, or long transactions (TSQL-14).
- Error handling without `TRY...CATCH` (TSQL-15).
- Schema changes outside the migration tool (TSQL-18).

## Enforced by tools (do not report)

Layout, keyword case and the rules enabled in `.sqlfluff`: `sqlfluff lint` runs before the developer stops.
