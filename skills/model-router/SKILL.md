---
disable-model-invocation: true
name: model-router
description: "On explicit request only, recommend generic model tier and reasoning effort by task difficulty, risk and total correction effort. No model switching, provider selection, prompt/agent design or non-model routing."
---

# Model Router - tiers, never model names

## Trigger

**Explicit-only.** Use only when the user explicitly requests Model Router. Do not invoke automatically because a plan needs tags. Recommend `tier · effort` per work slice for plans, task packages or execution contracts; do not execute a model switch. Concrete tier-to-model mappings are instance data, never invented here.

`strongest`: deepest reasoning, highest cost, only when justified. `mid`: cost-balanced execution default. `fast`: cheapest capability tier, suitable for bulk/parallel mechanical work (including authorized helper work, not permission to delegate).
Effort vocabulary: `low`, `medium`, `high`, `xhigh`, `max`.

| First matching slice nature | Tier | Effort band |
|---|---|---|
| Lookups, formatting, boilerplate, parallel read-only research, summarization, mechanical transforms | fast | low |
| Standard implementation, bug fix, single-area change, integration | mid | medium-high |
| Complex multi-file refactor, cross-module debugging, code review | mid | high |
| Architecture, cross-system coordination, high-stakes/irreversible judgment, hardest debugging, client-facing deliverables | strongest | high-max |

Bands are not literal output tokens; choose one vocabulary effort (`xhigh` is between `high` and `max`).

## Steps

1. **Classify:** identify the slice, audience, reasoning burden, reversibility and quality bar. Start with the FIRST matching row and its effort band, not the most expensive possible interpretation.
2. **Concrete risk escalation:** cross-file reasoning with real coupling, long-term architectural impact, client-facing deliverable judgment, multi-system debugging, or high-stakes/irreversible decisions justify `strongest`, even after an earlier row matched. State the actual signal. Read-only architecture/security review retains its risk tier; no writes does not mean no stakes. A privacy, offline or data-residency requirement is a separate placement signal favouring a local tier from the instance mapping, whatever the difficulty: put `Placement: local required (<signal>)` in the basis; if no local mapping can serve the slice, report the unmet requirement instead of routing it remotely.
3. **Hold cheap:** mechanically simple read-only work stays `fast · low` absent such judgment. Volume, file count, or proximity to a client/production system alone does not make a mechanical transform architectural. Separate formatting from approval or substantive deliverable judgment.
4. **Split mixed work:** bulk mechanical work plus one hard judgment is two slices with separate tags, not an averaged `mid`. If a slice keeps matching different natures, split and reclassify.
5. **Resolve uncertainty:** for a reversible borderline slice, choose the cheaper plausible tier and name an observable escalation signal as falsifier. For irreversible judgment, round up. Do not use uncertainty to bypass an already established architecture/client-facing/high-stakes signal.
6. **Calibrate:** prefer matched local outcomes at the same task/quality bar. Compare total effort to accepted completion, including failed attempts, retries, escalations, review and repair - not just the first cheap attempt. Repeated repairs can justify a stronger recommendation when the matched evidence supports it. Without comparable outcomes, label the route provisional/inferred; do not claim measured savings. If prices or usage are absent, cost is unknown. Do not invent measurements or request paid trials merely to finish a recommendation.
7. **Emit:** one tag and basis/confidence/falsifier per slice. Apply exactly the same matrix to planning and execution: mechanical planning can be `fast`; architectural or irreversible planning warrants `strongest`.

If the selected instance mapping folds unsupported effort (for example, no `xhigh`), still recommend the vocabulary effort. The instance owns any folding; do not invent a concrete model or silently change the recommendation to compensate. When a known instance mapping applies, state per affected slice how the instance would fold it, without changing the recommendation. When checking whether a local mapping fits, estimate weight memory as parameters x bits per weight / 8 x 1.2 bytes (rule-of-thumb heuristic, not a measurement; long contexts need more) and confirm against the runtime's reported usage. A small local model needs constrained decoding (grammar or JSON-schema mode) plus schema validation for reliable JSON; if unavailable, say so in the basis or escalate the tier.

## Output contract

`<slice>: <tier> · <effort> - Basis: <first row + concrete signal + any escalation/hold>; Confidence: <high/medium/low + reason>; Falsifier: <observable fact> -> <different tier, or split into named slices>.`

The falsifier must name the observable fact and the different tier (or the split) it would cause; an effort-only change (for example `mid · medium` -> `mid · high`) may be added after it but never satisfies it on its own.

High confidence needs an unambiguous task fit; a borderline row match is at most medium and names the deciding signal; missing critical context is low. Routing-fit confidence is not proof of measured quality or cost. Add `Evidence: measured <matched local outcome reference and total effort> | provisional inference; Cost: <supported observation> | unknown` where cost/outcome claims are at issue. If missing context prevents a defensible recommendation, state the missing fact instead of fabricating a tag.

Example: `Plan formatting: fast · low - Basis: row 1, reversible five-line layout edit, no substantive judgment; Confidence: high, purely mechanical; Falsifier: selecting a cutover strategy is in scope -> split into plan formatting (fast) and cutover strategy selection (strongest). Evidence: provisional inference; Cost: unknown.`

## Verify (executable)

Before returning, inspect every tag: only `strongest/mid/fast` and `low/medium/high/xhigh/max`; reject and correct invalid tokens using the intended task fit, not arbitrary string substitution. Each tag needs a basis, calibrated confidence and falsifier. No purely mechanical slice gets `strongest` by reflex; no architecture, client-facing judgment or irreversible decision is under-routed merely because it is read-only. Check mixed-slice separation, total-effort evidence and unchanged user settings.

Pass condition (observable): every slice line matches `^[^\n]+: (strongest|mid|fast) · (low|medium|high|xhigh|max) - Basis: [^\n]+; Confidence: (high|medium|low)[^\n]*; Falsifier: [^\n]+\.`, the number of matching lines equals the number of slices, and each `strongest` line names its bottom-row or escalation signal in Basis. Any miss means the check fails: fix the tag and re-run. The regex checks form only; routing quality rests on the manual inspection above.

Routing-quality check (observable): for each slice write the first matrix row it matches and the one signal that would move it to a different tier or split it (its Falsifier); when two rows match, the first matching row stands unless a step 2 risk signal applies; then escalate and name the signal in Basis. Then list every irreversible, client-facing or cross-system slice tagged below `strongest` and every mechanical slice tagged above `fast`. The check passes when each listed slice carries its hold or escalation reason in Basis, or has been retagged; an unexplained entry fails it. It also fails if any Falsifier lacks an observable fact or a resulting different tier or named split (an effort-only outcome counts as missing).

## Constraints

- Explicit invocation only, in body and metadata; discovery is not invocation.
- Recommend generic tier/effort only. Never name/select a concrete model or provider, redesign prompts/agents, or route non-model resources.
- Keep host/user model selection, defaults, credentials, paths, runtime wiring and task scope untouched. A recommendation grants no switching, spending, delegation or access authority.
- Never default to `strongest` "to be safe": each strongest tag requires a concrete bottom-row risk/reasoning justification. Never average mixed work or treat all read-only work as cheap.
- Do not route architecture, irreversible or client-facing judgment below its established risk tier without an explicit, evidence-backed escalation discussion; reversibility is not an exemption from known stakes.

## Attribution

- [Agent Skills: evaluating output quality](https://agentskills.io/skill-creation/evaluating-skills): controlled baseline comparisons and outcome-based skill evaluation.
- [Google SRE: eliminating toil](https://sre.google/sre-book/eliminating-toil/): distinguishing repetitive operational work from enduring engineering value.
