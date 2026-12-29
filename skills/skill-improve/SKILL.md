---
disable-model-invocation: true
name: skill-improve
description: "Repair or audit an existing skill by tightening its instructions and checking the result. Use when a skill misfires, is vague, or adds unnecessary work, or /skill-improve. NOT for creating a new skill or editing non-skill files."
user-invocable: true
argument-hint: "[skill-name]"
---
# Skill Improve - tighten the instructions, preserve the useful decisions

Work on one existing skill. Use an available skill-creator workflow for new skills.

## Steps

1. **Read the target.** Resolve the exact requested path/name to its owning source; use the catalog
   when available. Read SKILL.md, its relevant references and, where it keeps one, `eval.md`. Record the
   baseline line count. Use the owning update route for managed/generated copies, not a guessed path.
2. **Choose scope.** Repair a concrete defect; use the six-point bar for a full audit or unclear failure.
   Inspect actual artifacts before changing instructions. For missing/truncated trace events, use the
   recorder-coverage guidance in `references/qualification.md`; absence alone is not a defect.
   A narrow repair needs no full scorecard, separate plan file or unrelated rewrite; no change is valid.
3. **Tighten.** Replace the instruction causing the defect. Add criteria where a wrong choice changes
   correctness or safety; leave routine judgment open. Preserve name, scope, invocation policy and
   useful safeguards. Ask only about material missing information; remove redundant guidance.
4. **Sync affected evidence.** Edit `SKILL.md`; git holds history and rollback. Where the skill keeps
   an `eval.md`, update it when behavior or pass criteria change, with task-derived assertions against
   artifacts and receipts, and label new scenarios specified until executed.
5. **Verify and stop.** Run relevant checks below and those required by the owning repository.
   Report change, size difference, observed checks and unresolved gaps. Stop when the scoped task passes.

## The 6-point bar (full audits)

Score each point below 0 (absent), 1 (partial), or 2 (complete). A complete skill scores 2 on each.
A score is not execution evidence.

| Point | Check |
|---|---|
| Trigger | The description selects intended work and excludes likely misroutes. Material selection changes need real load/near-miss checks, separate from answer correctness. |
| Steps | Consequential choices have criteria; routine judgment does not need scripted branches. |
| Output | The deliverable is clear; require exact paths or sections only when the task needs them. |
| Verify | The claimed result has a relevant check and an observable pass condition. |
| Constraints | Keep non-obvious boundaries; remove duplicate or generic prohibitions. |
| Eval | A realistic failure scenario and artifact/receipt assertions match the current behavior; keep them in `eval.md` only where the skill already has one. |

For selection/dependency changes, check exact-name loading, negative triggers and reference resolution;
record the loaded path/hash. Use the existing source-bound contract for repeated/comparative claims.

## Output contract

The smallest repair at the owning source, affected eval updates, and a concise result that
states the SKILL.md line count before and after and names each check that was not run.
Keep the body at or below its baseline line count; growth needs an identified missing verification
or eval gate. Do not trade useful safeguards for a lower count. Full audits report before/after
scores and unresolved gaps. No extra report file is required unless requested.

## Verify (executable)

For shared targets, run the owning repository's own checks, then compare the size.

```sh
wc -l "$SKILL_DIR/SKILL.md"   # SKILL_DIR is the skill folder, e.g. skills/<name>
```

Pass: the repository checks exit 0 with no error lines, and `wc -l` is at or below the baseline recorded in step 1
(or the growth is tied to a named verification/eval gap). After editing, `ls` each exact path or skill
name the edited text routes to (a parent-folder listing is not enough); any missing target fails.
Do not invent check files or report unavailable checks passed.
Static validity is only packaging evidence. For material workflow changes, exercise the smallest safe
representative task and inspect its outcome; compare previous/candidate behavior where useful.
Name unrun checks. For repeated/comparative claims, load `references/qualification.md` and apply its
comparison screen; neither a self-score nor validator success proves superiority or live performance.

## Constraints

- Do not add sections, phrase bans or checklists merely to satisfy a rubric.
- Preserve precise triggers and security/approval boundaries; wording alone is not a defect.
- Do not claim a perfect score, certification or live pass without matching observed evidence.
