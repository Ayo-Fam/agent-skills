# Cross-system diagnosis

Part of [debug](../SKILL.md): a failure that crosses runtimes or subsystems (UI, queue, provider, CI, deploy), diagnosed by tracing one request through each hop, then repaired only at the proven seam when authorized. A bounded single-codebase bug stays with the debug steps, a broken n8n execution goes to n8n workflow debugging (a workflow-automation skill), and evidence that already names the cause needs no trace.

Deliverable: one concise report with (1) the reproduced failing boundary, (2) the leading cause, (3) the evidence that eliminated each alternative, each tied to a log line, trace or check output, and (4) either the repair with its verification or the unresolved uncertainty and the next discriminating check. Diagnosis-only requests end at (3); do not edit.

## Steps

1. State the observed symptom and inspect the smallest boundary first. Use existing logs and project checks before adding instrumentation or asking for facts the environment can provide. Preserve current state.
2. Try to retrieve the failing and last-green run logs and record the result. If either is unavailable, check every guard on the failing path in execution order and name the earliest one that could produce the observed status as the first-failing-hop candidate. Label any later mechanism "inferred", never deterministic.
3. Trace one correlation identity (job id, request id) through each hop. At each hop record separately: request accepted, work queued, external effect happened, result visible. The cause sits at the first hop where one of these is missing; a later symptom or a coincident change is not the cause.
4. Reproduce before changing behavior. A bounded readiness retry is fine for documented async startup; a retry that makes the failure disappear is not a fix.
5. Route by evidence:
   - Source defect: the [debug steps](../SKILL.md) to diagnose; `tdd-workflow` for an authorized behavioral repair.
   - Two or more causes still fit the evidence: [causal tracing](causal-tracing.md), one discriminating probe at a time.
   - CLI, daemon or interactive runtime: a CLI quality-testing skill (readiness, timeout, cleanup).
   - Measured slowness in application code: `code-profiler`; slow web pages: a web-performance skill. Measure first, do not guess from code style.
   - Shipped binary or package, or requested runtime reconstruction: `reverse-engineer-anything`. Ordinary source analysis does not need it.
   - Suspected vulnerability: report the suspicion and name `security-intelligence` for the user to select; do not widen access scope.
   - Flaky or repeated test failure: collect the failing boundary and offer a test-analysis skill; it runs only on the user's request.
6. Repair only the proven seam, and only when the request authorizes a fix.

## Verify

A repair passes only when the original failing input is re-run at the original boundary and observed to succeed, and every runtime the trace crossed (for example UI, queue, provider) shows the corrected result, plus the project's required regression checks. If any is not observed, report the failure as unresolved rather than fixed. Once acceptance is met, report; do not repeat the investigation.

## Constraints

- Production incident: an authorized rollback may be considered, but this procedure is not permission to deploy or change production data; ask first.
- Mutating state during investigation (restarting services, draining queues, rerunning jobs with side effects) needs the user's approval, since it destroys the evidence and can repeat external effects.
