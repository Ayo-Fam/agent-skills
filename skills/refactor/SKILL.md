---
disable-model-invocation: true
name: refactor
description: "Apply one named refactoring pattern while preserving behavior and proving it with tests. Excludes bug fixes, new features, and mixed-pattern invocations."
user-invocable: true
argument-hint: "[pattern] [file-path]"
---

# Refactor - one named pattern, behavior held constant, proven by tests

The seven patterns: **extract-function** (pull logic into a named function) · **split-component**
(break a large component into focused children) · **remove-duplication** (unify near-duplicate
blocks) · **simplify-conditionals** (early returns, guard clauses) · **extract-constants** (name magic
numbers/strings) · **introduce-types** (type untyped code) · **consolidate-imports** (dedupe/order).

No pattern given → pick from the code's worst smell - duplicate blocks → remove-duplication; nested
if/else → simplify-conditionals; magic literals → extract-constants; long function →
extract-function - and state the choice.

For seam-shaping refactors, prefer a deep module: a small interface that hides real behavior. The
deletion test decides if a boundary earns its keep - deleting a pass-through should remove complexity,
not spread it back across callers. One adapter is usually hypothetical; two adapters make the seam real.

## Steps

1. **Read** the whole target file - inputs, outputs, side effects - before editing.
2. **Baseline the tests.** Find the command (`grep -A2 '"test"' package.json`, or the repo's
   language default). Record baseline failures; proceed when unrelated failures do not block relevant
   equivalence proof. If they do, report the exact blocker without expanding repair scope.
3. **No coverage on the target?** Write one characterization test asserting its current output, run
   it green, then continue. Never refactor blind.
4. **Apply the single pattern.** Edit only what it requires - no renamed APIs, reordered logic, or
   adjacent-code changes. A second pattern becoming tempting is scope creep: finish and verify this
   one, then invoke again.
   For introduce-types or split-component, test through the public seam; do not expose internals just
   to make the refactor easier to test.
5. **Re-run relevant checks.** Equivalence tests must pass with no new failures; explain added test counts.
   New failure → diagnose first, then undo only owned failing edits while preserving unrelated changes.

For behavior-preserving work, compare old/new outputs and side effects over relevant boundary/error cases. A single characterization example is insufficient when ordering, mutation, retry or resource lifetime changes.

## Output

The edited file(s) in place, one pattern applied, no behavior change; any characterization test added
under the repo's existing test path; and a one-line summary:
`<pattern> on <file> - tests <before>→<after>`.

## Verify (executable)

```
<test-command>            # e.g. npm test / pytest
git diff --stat
```

Pass = relevant equivalence tests green before and after, no new failures, and the diff preserves behavior.
Record unrelated baseline failures and intentional characterization-test count increases.

## Constraints

- NEVER change observable behavior - same inputs, same outputs.
- NEVER combine patterns in one invocation.
- NEVER refactor without a green test (existing or characterization) proving equivalence.
- NEVER edit adjacent code "while you're in there".

## Scope and routing details

Refactor code with ONE named pattern - extract-function, split-component, remove-duplication, simplify-conditionals, extract-constants, introduce-types, consolidate-imports - holding behavior constant and proving it with tests. Use when refactoring, cleaning up code, or reducing complexity, or /refactor. NOT for bug fixes, new features, or any change that alters observable output (use debug or a feature task); NOT for combining multiple patterns in one invocation.
