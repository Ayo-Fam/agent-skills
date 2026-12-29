---
disable-model-invocation: true
name: data-migrate
description: "Plan and perform existing-data or live-schema migrations with tested recovery, dry runs and reconciliation. Excludes fresh schemas and ad hoc queries."
user-invocable: true
argument-hint: "[source] [destination] [description]"
---

# Data Migration - recovery planned and verified

Classify application rollback, schema reversal, data restore and forward repair separately. Prove
the selected recovery route on an isolated copy before production. A lossy transformation may have
no lossless down-migration; disclose that limit and obtain approval for the actual recovery tradeoff.

## Process

Start by distinguishing a plan, an isolated rehearsal and an authorized migration. Name the
source/destination, engine/version, mapping, write activity and requested boundary. Planning does
not authorize execution; report missing execution prerequisites without blocking useful design.

Scale the work to the requested migration. Before coding, identify required outputs and distinct
failure modes that can change acceptance; choose the smallest verification set covering those risks.
Reuse existing backup/test helpers and keep a small migration in a small script. Complete required
rehearsal, recovery and reconciliation before optional hardening. Group equivalent invalid inputs
into representative checks; expand only for a demonstrated gap or explicit requirement. Record each
result once in concise evidence with commands, outcomes and remaining limits. Stop when the agreed
task and checks pass; do not build an exhaustive test matrix or repeat the same evidence in several reports.

### 1. Audit source
Discover the actual project tools or connected database interface; do not assume a PostgreSQL
connector exists or use it for another engine. Inspect schemas, constraints, relevant indexes,
counts and representative edge records without exposing private values. Identify nulls, duplicates,
encoding, precision and timestamp semantics. The destination may be created by the approved plan.

**Identify hot tables now** - inspect the engine/version's lock and rewrite behavior. Choose an
appropriate online change, bounded maintenance window or shadow-table cutover; do not assume an ALTER is cheap.
For PostgreSQL foreign-key additions, use the version-scoped [FK reference](references/postgresql-foreign-keys.md).

### 2. Design target (expand/contract)
Map source→target fields; define transformations, type conversions, relationship changes. For live
application schema changes, consider **expand/contract**: add new columns/tables → establish write
coordination → backfill and reconcile → cut over → THEN drop the old path. If writes continue,
establish a tested snapshot/change-capture or dual-write boundary before backfill, including relevant
updates/deletes, and retain it through final reconciliation/cutover. An approved write pause is an
alternative; copying rows alone does not capture later changes. Never a destructive step before the new path is proven. Write the
migration script and the appropriate rollback, restore or forward-repair procedure.

### 3. Dry run (on a copy)
Run against an isolated copy with representative boundary data and the actual engine's tools.
A small subset can validate transformations but does not establish production lock duration or scale.
EXPLAIN ANALYZE executes its statement: run it only on the verified
isolated copy to inspect scans and locks, never as an assumed read-only production probe. Validate counts and integrity (FKs, unique constraints,
required fields); log failures.

### 4. Execute
- **Backup first**: use the verified engine-appropriate backup capability and record its identity
  and restore route. Backup failure or missing capability blocks execution. Check existing project
  tools before asking for a missing command; do not assume copying a live database file is consistent.
- **Hot tables**: keep locks within the approved budget. Choose a supported online change,
  shadow-table/cutover or maintenance window from the engine/version and measured workload.
- Choose batch size from measured lock/transaction limits and log durable progress.
- Quarantine row errors only under the agreed reconciliation policy; otherwise stop. Reconcile an
  interrupted batch before retrying so unknown commit state cannot duplicate or lose transformations.
- **Recovery path**: verify the selected restore/repair procedure, recovery window and treatment of
  writes made after the backup. A pre-migration restore alone can lose those later writes.

### 5. Verify
Reconcile identities, amounts, relationships and expected cardinality under the declared mapping.
Unexplained differences block cutover; an intentional aggregation need not preserve raw row counts.
Check edge-case records and affected old/new application compatibility before dropping any source path.

## Output contract

For planning, deliver the mapping, execution/reconciliation steps, recovery design and unresolved
prerequisites; do not imply that backups, rehearsals or migration occurred. For a rehearsal or
execution, record actual batches, failures, backup identity, recovery checks and mapping-based
reconciliation in the requested project evidence. Report completed versus pending work and the
recovery command's data-loss/window limits. Create an error log only when there are errors to report.

## Verify

- Where the migration triggers external effects: an external send (email, message, payment, webhook) is retried only with a provider-supported idempotency key or after the uncertain result has been reconciled (AWS Builders' Library, "Making retries safe with idempotent APIs").
- **Mapping reconciles**: identities, amounts, relationships and cardinality match the declared transformation.
- **Edge records**: check relevant null, duplicate, precision and time cases; random sampling alone is insufficient.
- **Referential integrity**: check required relationships and explain intentional exceptions.
- **Indexes/constraints**: inspect the actual target schema and required application access paths.
- **Recovery proven**: exercise the declared rollback/restore/repair on the copy, including concurrent-write handling.
- **Affected consumers**: verify application compatibility or downstream reads when part of the migration.

## Constraints

- NEVER claim a lossless reverse path without proof or execute without approval for the actual recovery limits.
- NEVER execute without a verified pre-migration backup, or without an isolated rehearsal that proves recovery and measures any applicable lock/interruption budget at representative scale.
- NEVER delete or overwrite source data until the target is reconciled and verified.
- NEVER exceed the authorized lock/interruption budget; an unmeasured shadow-table swap is not automatically safe.
- For a source-to-target copy, keep the source read-only unless change is explicitly required and authorized.
  Preserve timestamp meaning, offsets and local-time semantics; normalize instants only under the mapping contract.

## Scope and routing details

Plan and execute DB schema and data transformation migrations with expand/contract where suitable, tested recovery, isolated dry runs and mapping-based reconciliation. Use for existing data or live schemas, not fresh schemas without data or ad hoc queries.
