---
paths:
  - "**/*.sql"
---

# NRX3 standards, level 2: SQL Server / T-SQL (developer)

Applies to every `.sql` file of a SQL Server project, on top of `code-quality.md`, and to SQL written inside
application code. PostgreSQL projects use `postgresql-dev.md` instead (the installer copies one or the other). MUST and
SHOULD as defined in `code-quality.md`; sources in `.claude/nrx3-standards/SOURCES.md`.

**What the sources cover.** Microsoft publishes best practices for stored procedures [MS-PROC], guidance against SQL
injection [MS-SQLINJ] and a few recommendations in its syntax conventions page [MS-TSQLCONV]. Microsoft does not
publish a T-SQL layout style guide. Layout (keyword case, indentation, line breaks) is therefore left to SQLFluff with
the T-SQL dialect and the project's `.sqlfluff` file; that choice is the kit's [NRX3]. Naming of tables, columns and
procedures is a project decision: record it in an ADR.

**Tool-enforced:** `sqlfluff fix` after each edit and `sqlfluff lint` before you stop, when SQLFluff is installed.

## Objects and names

- **TSQL-01** MUST: Schema-qualify every object you create or reference (`dbo.Customer`, not `Customer`). [MS-PROC]
  [MS-TSQLCONV]
- **TSQL-02** MUST: Never name a user procedure with the `sp_` prefix (reserved for system procedures). [MS-PROC]
- **TSQL-03** SHOULD: End every statement with a semicolon (Microsoft states it will be required in a future
  version). [MS-TSQLCONV]
- **TSQL-04** SHOULD: Prefix Unicode string literals with `N` (`N'Montréal'`); without it the string is converted to
  the database's default code page. [MS-TSQLCONV]

## Queries

- **TSQL-05** MUST: No `SELECT *` in code: list the columns needed. [MS-PROC]
- **TSQL-06** SHOULD: Return and process only the rows and columns needed; narrow the result as early as possible.
  [MS-PROC]
- **TSQL-07** SHOULD: Do not wrap columns in functions in `WHERE` and `JOIN` predicates (it prevents index use).
  [MS-PROC]
- **TSQL-08** SHOULD: Use `UNION ALL` instead of `UNION` or `OR` unless distinct values are required. [MS-PROC]
- **TSQL-09** SHOULD: Check whether scalar UDFs used in a `SELECT` over many rows are inlined; avoid them otherwise.
  [MS-PROC]
- **TSQL-10** MUST: Handle `NULL` explicitly: it means unknown, not empty. Write predicates and aggregates that give the
  intended result when values are `NULL`. [MS-PROC]

## Stored procedures and transactions

- **TSQL-11** SHOULD: `SET NOCOUNT ON` as the first statement of a procedure body. [MS-PROC]
- **TSQL-12** MUST: No SQL built by concatenating input. Use typed parameters (procedure parameters, `sp_executesql`
  with parameters, the client's parameter collection). If an identifier must be dynamic, wrap it with `QUOTENAME()`
  and size the buffers so nothing is truncated. [MS-SQLINJ]
- **TSQL-13** MUST: Validate inputs (type, length, format, range) before using them. [MS-SQLINJ] [MS-PROC]
- **TSQL-14** MUST: Changes that must succeed or fail together run in an explicit transaction
  (`BEGIN` / `COMMIT TRANSACTION`), kept as short as possible. [MS-PROC]
- **TSQL-15** MUST: Handle errors with `TRY...CATCH`, and report them with `THROW`. [MS-PROC]
- **TSQL-16** SHOULD: In tables created inside a procedure, state `NULL` or `NOT NULL` for every column and use
  `DEFAULT` where a column must not receive `NULL`. [MS-PROC]

## Reviewable changes

- **TSQL-17** MUST: Every `EXEC`, `EXECUTE` or `sp_executesql` with dynamic SQL is flagged in the pull request so the
  reviewer checks it for injection. [MS-SQLINJ]
- **TSQL-18** SHOULD: Schema changes go through the project's migration tool, never by hand on a shared database.
  [NRX3]
