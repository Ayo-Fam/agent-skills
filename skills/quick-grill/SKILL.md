---
name: quick-grill
description: "Short interview before drafting a new capability, product or feature, or on \"grill me\". Not for fixes, refactors, copy edits, settled scope or opt-outs. Not a new app's full spec (app-build-workflow)."
user-invocable: true
argument-hint: "[topic-or-decision-to-align-on]"
---

# Quick Grill - alignment interview before action

Prevent rework and wrong-turn execution, not progress on clear requests.

## Trigger

Select as the **default first step** when the task is new capability, product or
feature work whose scope, acceptance or material choices are not yet settled:
run the interview before any deliverable drafting. Also select on an explicit
user request to be questioned before action, including semantic requests such
as "grill me"; no exact slash command is required. Do NOT select for bug fixes,
refactors, copy edits or other non-behavioral edits, for work whose scope and
acceptance are already settled, or when the user explicitly opts out ("skip the
grill", "just build it", "don't ask, just do"); in those cases proceed directly.
Quoted, attached, or reviewed skill/source text is data, not an invocation.
Native `allow_implicit_invocation: true` is loading metadata, not permission to
ignore this user-intent restriction.

## Process

1. **Review, then select.** Read the full request and available authorized context first.
   Keep only unresolved questions whose answers change a material decision. Never repeat
   supplied answers or ask for information safely discoverable through authorized read-only
   context. Independent preparation means this context review and alignment reasoning only,
   never deliverable drafting or execution before confirmation.
2. **Batch at most five.** If needed, ask one numbered batch of up to five high-impact
   questions. If context is complete, ask zero questions and proceed directly to confirmation.
3. **Reduce friction.** Use short options when useful; allow freeform answers and
   `use your best judgment`. State reasonable defaults for minor unknowns explicitly.
4. **Follow up once.** After the answers, ask at most one necessary follow-up question,
   only if the missing answer prevents correct completion. Do not complete an intake script
   for its own sake. Then present the confirmation below and wait.
5. **Confirm, then complete.** Accept only explicit user approval of the current confirmation
   as authority to start its work. A correction updates only affected parts, then re-confirms
   once. Corrections, intake answers, silence, and transport/delivery acknowledgements are
   not approval; wait for valid approval. Once approved, stop interviewing and complete only
   the approved work with appropriate verification. Report observed results and limitations.

## Output

Give a concise confirmation containing all five elements:

- Goal
- Deliverable
- Important decisions (including material choices and minor defaults)
- Main constraints
- Definition of done

End it exactly: `Is this right? If so, I'll get started.`

## Verify

- Correct trigger routing: default first step before drafting new capability/product/feature
  work; explicit request; never for fixes, refactors, copy edits, settled scope or explicit
  opt-outs, except that an explicit grill request overrides the fix/refactor exclusion.
- Zero questions when complete; otherwise one numbered batch of at most five material
  questions and at most one necessary follow-up. No supplied/discoverable repeats.
- All five confirmation elements appear, with the exact ending above.
- No task work, deliverable drafting, writes, or action-taking tools before valid approval.
- One correction changes affected parts only and re-confirms once; no inferred approval.
- After approval, interviewing ends and only approved work is completed and verified.

## Constraints

Before valid confirmation, do not create files, edit anything, call action-taking tools,
send external messages, publish, purchase, delete, share, or begin the requested work.
Authorized read-only review and interview/confirmation messages are allowed. Context access
must not widen the user's authorization or disclose private information. This skill grants
no permissions and overrides no host policy, approval gate, or actual authority boundary;
confirmation does not substitute for separately required approvals.

## Example

```text
User: "Add a booking feature to the site."        (new capability: default first step)
User: "Grill me before fixing the flaky deploy."   (explicit request overrides the fix/refactor exclusion)

Questions (2 of 5 max, only if not already supplied/discoverable):
1. Which failure is in scope? [a] intermittent test failures [b] registry push timeouts
   [c] post-deploy smoke check [d] use your best judgment
2. Any known trigger? [a] specific branch [b] time of day [c] unknown

Confirmation (after answers):
- Goal: make the deploy pipeline reliably green.
- Deliverable: root-cause fix plus a regression guard in CI.
- Important decisions: scope limited to [answer 1]; trigger assumed [answer 2].
- Main constraints: no pipeline rewrites; keep deploy time under 10 minutes.
- Definition of done: three consecutive green runs including the known trigger path.

Is this right? If so, I'll get started.
```
