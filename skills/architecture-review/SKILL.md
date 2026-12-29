---
disable-model-invocation: true
name: architecture-review
description: "Read-only review of code organization, boundaries, coupling, test seams, and scale or launch risks. Excludes architecture design from scratch, refactoring, and website audits."
user-invocable: true
argument-hint: "[project-path-or-structure] [goal]"
---

# Architecture Review - name the coupling that will hurt first

Review the shape of the system, not the taste of filenames. A finding must point to a concrete boundary,
dependency direction, test seam, or scaling bottleneck.

## Steps

1. **Frame the product goal.** State what the system is trying to become and the scale/launch pressure
   the architecture must survive. Missing goal → ask once or mark assumptions.
2. **Map the structure.** Read folder tree, entrypoints, module boundaries, data layer, API/UI seams,
   background jobs, config, tests, and deployment wiring when present.
3. **Check architecture risks:** mixed business logic and infrastructure, circular or inward-pointing
   dependencies, weak domain boundaries, hard-to-test seams, duplicate sources of truth, global mutable
   state, scale bottleneck folders/files, and stack convention drift.
4. **Separate decisions from defects.** Report a finding only if one holds: a plausible next change
   must edit 3+ modules or the same fact in 2+ places; the logic cannot be tested without live
   infrastructure; a dependency points from stable core to volatile edge (or forms a cycle); or it blocks
   the stated launch/scale goal. Otherwise an unconventional but consistent pattern is a decision: list it
   under Good decisions.
5. **Rank by blast radius.** High = blocks launch or risks data loss/corruption at the stated scale;
   medium = the next planned feature crosses the boundary; low = cost appears only beyond stated scale.
   Recommend the smallest boundary correction first (one interface, move, or test seam); propose a
   rewrite only when the shape blocks launch and no smaller move removes the block.

Test a concrete change scenario against the claimed module boundary: identify the public contract and which change should stay local. Folder names alone do not establish loose coupling.

## Output

- **Context:** goal, scope read, and assumptions.
- **Map:** current boundaries and dependency direction.
- **Findings:** file/folder, architectural issue, why it matters, evidence, severity, smallest fix.
- **Good decisions:** conventions to keep.
- **Next move:** one low-blast-radius change or proof to run before launch.

## Verify

- Every finding cites a file/folder or named supplied structure line.
- At least one positive convention is named, unless the supplied scope is too small.
- The top recommendation is smaller than a full rewrite, or the output explains why no smaller move works.

## Constraints

- NEVER invent files, frameworks, or scale requirements not in the supplied scope.
- NEVER demand a fashionable architecture without tying it to a real change/test/release cost.
- NEVER edit code in review mode; remediation is a separate task.

## Scope and routing details

Read-only architecture review of a project structure or codebase before scale or launch - boundaries, coupling, business-logic placement, test seams, bottlenecks, and stack conventions. Use when asked to review architecture, folder structure, separation of concerns, launch readiness from a code-organization view, or /architecture-review. NOT for strategic architecture design from scratch (use a design or specification skill), NOT for behavior-preserving edits (use refactor), NOT for website audits (use a website audit skill).
