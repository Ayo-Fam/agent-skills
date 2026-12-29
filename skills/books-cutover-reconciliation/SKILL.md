---
disable-model-invocation: true
name: books-cutover-reconciliation
description: "Prove books system-of-record cutover and reconciliation across QBO, Zoho, AP, and opening balances. The agent proposes; it executes a write only when the owner explicitly authorizes that step. Excludes tax advice and receipt filing."
user-invocable: true
argument-hint: "[source] [target] [as-of-date]"
---

# Books Cutover Reconciliation - a target-only report never supports a GO

Use this when the question is whether the target books are actually fit to replace the source.

## Procedure

1. **Lock and state the accounting boundary** before pulling any numbers - source, target, as-of
   / cutover date, **which ledger is canonical for this decision**, and the write posture (read-only,
   dry-run, or authorized for reversible writes; default read-only). Also fix scope: which accounts
   and modules are in, and what is explicitly out (historical cleanup, tax filings). Canonical ledger
   unknown blocks a definitive verdict; absent write authorization keeps the task read-only.
2. **Pull live evidence from both sides** - source exports or live API pulls; target reports and
   record-level checks; current operational artifacts (invoices, bills, payments, journals,
   undeposited funds, card and bank balances). Watch for report quirks that fake a gap **or a match**: a target
   report that requires `to_date` and silently returns today instead of the cutover date, or one that
   splits retained earnings and current-year earnings on a different fiscal basis. Before accepting
   any match at the cutover date, prove the report's as-of basis (an echoed date in page_context is
   not proof) and re-measure with an explicit `to_date`. A match produced by a journal computed as
   target minus current balance is true by construction and proves only that the journal posted.
3. **Classify every gap before proposing a fix** - report/presentation artifact · missing batch ·
   posting-field vs GL divergence · opening-balance error · unapplied payment or credit · job-costing
   / class / project dimension lost (matching GL totals with lost job tags is still a gap) · out-of-scope
   cleanup, tax filing, or historical source corruption. A field update that changed UI presentation
   without re-posting the GL is the classic trap; so are balances right only because two errors cancel.
4. **Build the reconcile packet** - per account or module: source value, target value, delta,
   root-cause class, proposed action. Separate current-state accuracy from historical artifacts still
   present. Anything not safe to write automatically is a **named blocker**, not a line buried in
   narrative.
5. **Execute only replay-safe actions** (the agent proposes; it executes a write only when the owner explicitly authorizes that step; otherwise stop at the proposal) - checkpointed scripts, reversible record updates, deletions
   only where a rollback handle already exists. **A write step with no rollback path is a stop.**
6. **Verify the retirement gate** - scoped current balances match the canonical source; operational
   forward flow works in the target; remaining blockers are explicitly named as migration blockers,
   tax blockers, or non-blocking historical artifacts.
7. **Return a cutover verdict** - **GO** (target may replace the source for the scoped operation),
   **NO-GO** (source stays live; a blocking gap remains), or **PARTIAL** (forward operations may
   continue in the target, but the source cannot be retired yet).

A user asking whether the migration is complete when the real blocker is tax or historical cleanup
gets that named as out-of-scope, not folded into the verdict.

Reconcile opening customer/vendor balances to AR/AP control accounts, dated invoice identities and any opening adjustment account. Matching general-ledger totals cannot establish correct counterparties or rule out duplicate historical invoices.

## Output

A reconcile packet that opens with the locked boundary (source, target, cutover date, the ledger named
as canonical, write posture), plus the cutover verdict:
- The per-account/per-module table (source value, target value, delta, root-cause class, action). Every
  scoped account gets its own row with both balances, matching ones marked as matching with no action,
  and every record the checks surfaced is classified - zero-balance or opening-import artifacts included.
- Open invoices and bills, by record: each side's open total tied to its AR or AP control balance, and
  every missing, extra or duplicate record named with its party and amount. Equal totals and equal
  record counts can hide a missing record behind a duplicate; say so when they do.
- What must be true before GO: the exact record or entry to correct (one with the wrong date is
  corrected, not posted again), the evidence and the authorized decision an undetermined item needs,
  and a fresh reconciliation of ledgers and open items.
- Current-state accuracy separated from historical artifacts still present.
- Blockers named as migration, tax, or non-blocking historical.
- **The verdict - GO / NO-GO / PARTIAL** - carrying its **basis** (which statements and ledgers were
  compared, at record level, for the scoped accounts as of the cutover date), a **confidence** capped
  by coverage (any unpulled statement, out-of-scope module, or unclassified delta lowers it; double
  entry keeps a trial balance in balance even when accounts are wrong, so when the target trial
  balance's totals are verified equal while nonzero account deltas offset, say that it balances and
  hides those deltas, and list and isolate each), and
  the **falsifier** - the missing statement or unexplained delta that would flip GO to NO-GO or PARTIAL.

## Verify

- Every blocking delta is assigned to a root-cause class.
- For GO, current target balances match the canonical source for the scoped accounts or modules; for
  NO-GO or PARTIAL, every delta is listed and classified.
- Any write step used a reversible path and produced observable proof.
- The closeout states clearly whether the source can be retired now, later, or not yet.

## Constraints

- NEVER retire a ledger from a target-only report not cross-checked at record level.
- NEVER write to live books without a rollback path or replay-safe checkpoint.
- NEVER send a system you may only read anything but reads: for an HTTP API, GET or a call its
  documentation names as a read, with no OPTIONS probe and no test post to see whether writing works.
- NEVER collapse current-state truth and historical cleanup into one yes/no answer.
- NEVER treat tax or accountant cleanup as done just because operational invoicing works.
- NEVER report closure by assertion - closure is matched totals with observable proof.

## Scope and routing details

Run a system-of-record books cutover and reconciliation packet - QBO, Zoho, AP/vendor, opening-balance, and ledger-retirement proof. Use when source and target books disagree, the user asks if a migration is actually complete, or a ledger may be retired. NOT for the tax/compliance rule behind an entry (use an accounting skill), NOT for receipt OCR/renaming/filing (each company needs its own scoped procedure, kept in that company's workspace), NOT for unauthorized corrective posting (the agent proposes; it executes a write only when the owner explicitly authorizes that step).
