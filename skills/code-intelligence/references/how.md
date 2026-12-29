# How - trace current mechanism

## Trigger

Use only when the user explicitly selects How with a symbol, file, route, command or feature in an identified source target. This internal procedure inherits the umbrella's explicit-only invocation safeguards; a matching question alone does not activate it. Ask one bounded clarification if the target or entrypoint remains materially ambiguous.

## Steps

1. **Anchor current source.** Resolve the actual entrypoint and its caller or trigger. Inspect the current working source, including relevant local changes; record the revision when available and do not treat HEAD as proof of working-tree contents. Name competing starts and ask once unless one is clearly primary. Never substitute remembered framework behavior for source.
2. **Read the connected path.** Inspect the entrypoint, direct callers/callees, behavior-changing configuration, schemas/types, tests and generated artifacts. Trace data and control flow, not just a list of function names. Stop where execution leaves the available repository; name the external boundary and contract without claiming unseen implementation behavior.
3. **Build an ordered flow.** Follow trigger -> validation -> state/data transformations -> side effects -> return/output. Include actual error branches, early returns, asynchronous boundaries and dispatch decisions where present. Follow inputs through transformations and state ownership to outputs; do not invent a missing edge.
4. **Resolve dispatch honestly.** Identify selectors such as flags, configuration, registry lookup, adapters and dependency injection. Show relevant branches and the evidence for branch selection. When the explanation depends on runtime dispatch, verify a bounded real call or trace only if available, safely isolated and already authorized. Inspect command effects first, including hooks and receipts; do not run a probe that mutates the target, contacts an external service or causes a consequential side effect. Any necessary temporary output belongs in a fresh task-owned directory, never a shared directory. Prefer existing relevant execution evidence when adequate. Otherwise report source-only inference, missing flag values or caller context, and unresolved runtime selection. A static call graph is not observed execution.
5. **Name seams and invariants.** Identify hooks, adapters, feature flags, lifecycle order, state/data invariants and repository boundaries a maintainer must preserve. Cite each mechanism claim using precise current `file:line` or line ranges. Distinguish what code permits from what an observed run actually did.

## Output

- **Entrypoint:** resolved target, source context and why this caller/trigger is the correct start.
- **Flow:** numbered, source-cited control/dispatch path, including real error branches and observed versus source-only status. Give each branch or fallback its own citation, even when several share one line.
- **Data/state:** inputs, transformations, ownership, outputs and side effects with citations.
- **Seams:** extension points, external/async boundaries, lifecycle and invariants with citations. Name each network, process or provider call as an external boundary whose remote behavior is not asserted. Describe what exists; do not add how-to-extend or fix advice.
- **Unknowns:** missing edges, caller/config/trace evidence and the specific read or bounded command that could resolve each. Naming a command grants no permission to run it. State when there are no known gaps within the traced scope.

## Verify

- Recheck each citation against the actual current source; every flow step and mechanism claim must be supported, not merely decorated with a nearby line number.
- Include at least one caller or trigger and one output/side effect, or explicitly explain why the available scope is static-only and name the missing evidence.
- Account for real data changes, dispatch selectors and error paths; do not claim a selected branch was observed without relevant execution evidence and conditions.
- Identify external boundaries. Unread or unavailable external behavior stays unknown; inspected local call sites establish only the local contract.
- Confirm that any execution stayed within existing authorization and safety boundaries. Source-only work must say that no runtime execution was verified.

## Constraints

Do not mutate target code or produce rationale, debugging or refactoring advice. Do not hide missing caller context, infer actual flag values from defaults alone, or execute just to make an explanation look verified. If safe authorized execution is unavailable, finish the useful source-only explanation with explicit unknowns rather than installing tools or broadening access.
