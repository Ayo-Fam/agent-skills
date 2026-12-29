# Why - recover rationale without inventing it

## Trigger

Use only when the user explicitly selects Why for a decision, symbol, file or behavior in an identified target. This internal procedure inherits the umbrella's explicit-only invocation safeguards. Frame the precise decision and alternatives implied by the question; ask one bounded clarification if that target is missing or materially ambiguous.

## Steps

1. **Collect decision evidence.** Read relevant nearby comments, docs, specs, ADRs, plans, tests, changelog and available local git history. Search the target/symbol plus decision terms such as `because`, `rationale`, `tradeoff`, `ADR`, `deprecate`, `migration`, `compat`. Keep searches bounded to the decision. Record a null search with its query, scope, result and access/history limitations; absence in that scope is not proof that rationale never existed.
2. **Read ADR status first.** Determine accepted, proposed, rejected, superseded or unknown status before context, decision and consequences. A superseded ADR documents an earlier decision, not current intent. Follow an available supersession link and verify what the successor actually says; status alone establishes neither the replacement's rationale nor who intended it.
3. **Classify evidence.** Label each finding as **explicit decision**, **code constraint**, **historical change**, **test-encoded requirement**, or **inference**. Cite documents/code with precise `file:line` or line ranges, and history with a commit reference and relevant path. Current behavior and tests can establish constraints, not original intent by themselves.
4. **Reconcile chronology.** Check contradictory history and supersession before attributing current behavior to an older rationale. Identify the original decision, dated later changes/constraints, and present implementation separately using available source and commit evidence. Where dates/order are unavailable or conflicting, say so. An accepted ADR may still disagree with later code; report the disagreement rather than silently choosing a tidier story. Later changes do not retroactively rewrite earlier intent.
5. **Explain trade-offs and uncertainty.** State documented benefits, costs, constraints and alternatives; distinguish alternatives actually considered from those merely implied by the question. Label any inferred trade-off. If explicit rationale is absent, say `No explicit rationale found` before any best-supported inference; if evidence supports none, leave the rationale unknown. Include evidence that would falsify an inference or change the answer. Check at least two evidence surfaces (for example docs and git history), or explain exactly why only one exists or is accessible; name missing surfaces without pretending to have searched them.

## Output

- **Question:** the exact decision/behavior and alternatives under discussion.
- **Answer:** explicit rationale with its time/status scope, or `No explicit rationale found` followed by a separately labeled supported inference, or unknown if none is supported. Distinguish original intent from later constraints and present behavior.
- **Evidence:** classified bullets with `file:line`, commit/path references, or named null searches. Include ADR status, material chronology/conflicts, surfaces checked and access limitations.
- **Trade-offs:** supported benefits, costs, constraints and alternatives; separate documented consideration from present-day analysis.
- **Falsifier:** concrete missing or contrary evidence that would change the answer, especially any inferred rationale. Do not invent a falsifier or rationale merely to fill a heading.

## Verify

- At least two distinct evidence surfaces were checked, or their absence/inaccessibility and resulting limits are stated; two lines from one document do not establish two independent surfaces.
- Every evidence bullet has an appropriate citation or named null search. Reopen cited text/history as needed to ensure it supports the attributed claim.
- Explicit rationale, constraints, historical changes, test requirements and inference remain distinguishable. No current behavior alone is presented as evidence of original intent.
- ADR status was checked before using its rationale; contradictory history and available successor records were reconciled or left explicitly unresolved. Do not assert undocumented successor intent.
- Trade-offs and the falsifier are evidence-bounded. Unknown rationale remains unknown even when a plausible story would sound helpful.

## Constraints

Do not rewrite history, assert inferred history as known intent, or turn rationale recovery into runtime walkthroughs, concept lessons, causal debugging, refactoring or external research. Do not fetch remote history or contact authors/services to fill gaps without separate authorization. Do not edit code, ADRs, tests or repository history, or cause consequential side effects for an explanation.
