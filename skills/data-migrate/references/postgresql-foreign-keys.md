# PostgreSQL foreign-key additions

Use only for PostgreSQL FKs; confirm the actual major version and table restrictions.
Procedure checked against the PostgreSQL 18 documentation on 2026-11-03.

For an eligible existing table, consider `ADD CONSTRAINT ... FOREIGN KEY ... NOT VALID`
in a short transaction and commit it before `VALIDATE CONSTRAINT` in a separate
transaction. The first step skips the old-row scan while enforcing subsequent changes.
It takes `SHARE ROW EXCLUSIVE` on both tables; validation takes `SHARE UPDATE EXCLUSIVE`
on the altered table and `ROW SHARE` on the referenced table.

Locks can wait and remain until transaction end. This is not a zero-blocking guarantee.
Inspect existing violations, choose observed lock/wait limits within the authorized
budget, rehearse on the actual engine, and confirm validation completed before treating
the constraint as validated. A shadow-table swap also needs its own verified lock budget.
Planning SQL is not authorization to execute it.

Sources: [PostgreSQL 18 ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html)
and [lock behavior](https://www.postgresql.org/docs/18/explicit-locking.html).
