---
disable-model-invocation: true
name: blast-radius
description: "Assess evidenced downstream risks of a small diff or risky refactor. Excludes destructive-operation approval, root-cause debugging, and broad code-quality review."
user-invocable: true
argument-hint: "[diff-or-scope]"
---

# Blast Radius - prove the safety fact

Find the breakage a grep won't show. A convincing risk list is not proof; the useful output is the
small set of facts the change is safe because of, pushed as far down the proof ladder as is cheap.

## Steps

1. **Scope the change.** Read the diff or named files. State what behavior changed, including data
   shape, timing, side effects, external contracts, and deleted assumptions.
2. **Name the safety fact.** Find the one fact that would make the scary cases harmless, such as “this
   path only sees normalized IDs” or “this cleanup only touches expired rows.” If there are two, name
   both; a long list means the scope is too broad.
3. **Look past symbol search.** Check callers, serialized data, config, feature flags, DB columns,
   generated files, other-language consumers, lifecycle timing, and pinned dependency behavior where
   relevant. Null searches count as evidence when the query is named.
4. **Prove or downgrade.** Push each safety fact down this ladder: asserted < `file:line` cited <
   failure path impossible < script/test runs real code < reproduced in the running app. Anything below
   script/test is `UNPROVEN`; do not round it up.
5. **Separate risks from cleared paths.** Keep only risks with a plausible path and cost. Move checked
   but harmless cases to Cleared with the evidence that killed them.

Separate statically established dependencies from runtime observations and unresolved reachability. For serialized interfaces, replay supported old/new consumer fixtures before calling the change compatible.

## Output

- **Change:** what behavior changed.
- **Safety fact:** the fact, proof level, and proof command/path/output. Mark `UNPROVEN` if below script/test.
- **Risks:** each risk names break path, likelihood, impact, evidence, and cheapest check.
- **Cleared:** checked paths that are safe, with the citation or null search.
- **Before merge:** the one command or manual repro that catches the highest-risk failure.
- **Guard:** when the change retires a literal value or contract (phone number, ID, endpoint, flag), recommend a standing check (CI grep or test) that fails on the retired value, with an allowlist for historical records, not only a one-time pre-merge command.

## Verify

- At least one safety fact is named, or the scope is declared too broad to assess honestly.
- Every factual claim has a `file:line`, command output, artifact path, or named null search.
- The top safety fact reaches script/test proof when cheap; otherwise the output says why it stayed `UNPROVEN`.
- Risks and cleared paths are separated; no generic “could break things” bullets remain.

## Constraints

- NEVER substitute a risk writeup for an executable proof when a cheap proof exists.
- NEVER invent callers, APIs, data shapes, or incident history.
- NEVER treat a symbol grep alone as complete blast-radius coverage.
- NEVER approve destructive or production action; this skill informs the next gate.

## Scope and routing details

Prove what a small change could break beyond the visible diff - identify the one safety fact the change depends on, test it with real code when cheap, and return only evidenced risks. Use when reviewing a diff, asking 'what could this break', checking a risky refactor, or /blast-radius. NOT for destructive-command approval (use security-intelligence, careful mode, when the user selects it), NOT for root-cause bug fixing (use debug), NOT for broad code-quality review.
