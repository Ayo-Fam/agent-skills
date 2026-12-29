# Causal Tracing - preserve uncertainty until evidence discriminates

Part of [debug](../SKILL.md): trace an ambiguous observed outcome with competing hypotheses when explicitly asked why something happened and evidence does not yet justify one cause. Not for implementation or forced root-cause certainty.

## Procedure

1. State the observation without interpretation and define the exact why-question.
2. Generate at least two materially different hypotheses when ambiguity exists (code path,
   config/environment, measurement artifact, orchestration, or assumption mismatch).
3. For each hypothesis, collect evidence for, evidence against, missing predictions, and evidence
   strength: controlled reproduction/direct source; primary artifact; independent convergence;
   inference; circumstantial clue; speculation.
4. Actively seek the strongest disconfirming evidence for the current leader. Ask what should be
   present if it were true and whether that evidence exists.
5. Run a rebuttal round from the strongest alternative. Down-rank hypotheses contradicted by stronger
   evidence, dependent on extra assumptions, or unable to make a distinctive prediction.
6. State the current best explanation with calibrated confidence. If evidence remains insufficient,
   stop without a verdict and name the critical unknown.
7. Recommend the single cheapest discriminating probe most likely to separate the top hypotheses.

Before a diagnostic intervention (run it on a scratch copy or an isolated fixture, never in the user's workspace), state the controlled variables, the observation that would distinguish competing causes and a stop condition. A correlated change alone does not establish causation.

## Output

Observation · ranked hypothesis table · evidence for/against · rebuttal · current best explanation
or explicit uncertainty · critical unknown · discriminating probe.

## Verify

- Facts, inferences, and unknowns are separated.
- Ambiguous cases retain at least two hypotheses until evidence down-ranks one.
- The favored explanation receives a real disconfirmation attempt.
- No code or workspace state was modified.

## Constraints

- NEVER treat correlation, stack order, naming, or temporal proximity as causal proof.
- NEVER implement a fix in tracing mode.
- In read-only mode, copy artifacts into task scratch before running tools that may create caches or indexes (e.g. `xcrun xcresulttool` creates database.sqlite3 inside `.xcresult` bundles; sqlite readers may create -wal/-shm files).
- NEVER force convergence; uncertainty plus a discriminating probe is a valid completion.
- Implementation defects with a reproducible failure route to the [debug steps](../SKILL.md); this procedure covers ambiguous outcomes with competing hypotheses.
