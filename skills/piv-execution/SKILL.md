---
name: piv-execution
description: "Plan, implement and verify a non-trivial change: state scope and proof first, finish only on observed checks. The plan-and-proof wrapper; behavior changes inside it follow tdd-workflow. Not for questions, status or trivial edits."
---

# Overview

Define done and its proof, make the smallest change that reaches it, verify the path that really matters, then stop. Evidence is bound to the revision or content hash it was observed on. Size the ceremony to the change: a question or status request gets a direct answer, a trivial documentation or typo edit is made and inspected with no separate plan, and a behavior change gets all three steps.

## Plan

Before the first modification, write the plan where it can be seen - in the reply, or the task's evidence file when working unattended - in one paragraph: scope (what is in and what is out), the intended observable result, and the proof - the exact check that will show it, chosen now and not after the edit. Add material risks or dependencies only when they exist. If the proof cannot be named, the task is not understood yet: resolve that first. A plan that first appears in the final report is a summary, not a plan.

## Implement

Make the smallest useful reversible change that preserves the project's
boundaries: each rule has one source, generated output is changed through that source, secrets stay out, and the project's own module boundaries hold. Stay inside the stated scope; a needed change outside it is a new plan line, said before it is made.

Bind verification to the inspected source revision or content hash. A later relevant edit invalidates the affected evidence; rerun those checks before reporting completion. A documentation-only edit may reuse unaffected evidence when its scope is stated.

## Verify

Run the relevant validator, test, or smoke check - the narrow one first, then the project's broader gate when the change warrants it. Read the output before making
any completion claim, and name the evidence level reached (inspected, locally verified, live verified or unverified). A local pass does not stand in for a required live check.

## Output

Record, in the reply or the task's evidence file when unattended, the plan as stated, what changed, each check with its command, observed result and the revision or content hash of the files it ran on (taken after the last edit), and what was not run with the reason - say so when the project has no broader gate; the final reply follows the runtime's response contract. Done when every claimed result has a check observed on the final revision. "Should pass", or a check from before the last relevant edit, is not done. A failed or blocked check is reported as such.

## Constraints

- The plan authorizes nothing. Approval gates for consequential actions (spending, publishing, destructive or production changes) stay where they are.
- Never weaken, skip or delete a failing check to reach done, and never widen scope to make one pass: report it.
