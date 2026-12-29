---
disable-model-invocation: true
name: code-profiler
description: "Rank performance bottlenecks (slow function, endpoint, job, render path, N+1, memory growth, scale cliffs) by measured or complexity evidence. Use for slow code or /code-profiler. Not for Core Web Vitals or page speed (a website audit skill), refactors (refactor), crashes or wrong output (debug), structure review (architecture-review) or platform profilers for SwiftUI, iOS traces and Android."
user-invocable: true
argument-hint: "[file|symbol|route|trace] [scale]"
---

# Code Profiler - measure the bottleneck before optimizing

Find the cost that matters at scale. A style smell is not a performance finding until it has a measured,
complexity, or hot-path basis. Default scope is review-only: report, do not edit source.

## Steps

1. **Scope the hot path.** Resolve the function, component, route, job, or trace. If the user gives only
   "slow" and the repo has several candidates, ask once for the action and target scale; otherwise pick the
   likeliest entrypoint and say so.
2. **Pick the baseline basis.**
   - Existing benchmark, profiler output, trace, or slow-query log in the repo: use it.
   - None, but a local run on synthetic or fixture data is cheap and side-effect free: time it at two input
     sizes, at least 5 runs each after one warmup, and report median and spread.
   - Otherwise (needs production data, network, paid services, or a long setup): derive complexity from code
     and label the basis `source-only`.
3. **Find the cost classes** in the hot path: N+1 or chatty I/O, O(n^2)+ loops or repeated scans, blocking
   work on a latency path, unbounded retention (caches, listeners, accumulators), oversized payloads,
   repeated renders or recomputation, cache miss paths, work done before it is needed.
4. **Estimate impact at target scale.** Compare small vs target (for example 100 vs 100,000 records). Keep
   units visible: ms, queries, bytes, allocations, renders. Extrapolate a measurement only along the growth
   order you can show; otherwise say it is not extrapolated.
5. **Rank.** Measured share of total time, or the term that dominates at target scale, ranks first. A
   micro-optimization never outranks a measured or scale-dominant cost. A stub or in-memory fake hides
   I/O cost, so a local timing cannot rank chatty I/O: rank each I/O finding by its call count at the
   small and the target size times a stated per-call latency assumption, state those counts in the
   finding itself, and say which finding dominates under that assumption.
6. **Propose the smallest safe optimization** with its behavior risk and the exact before/after check
   (same input, same workload, same build and device configuration, outputs compared equal).

## Output

- **Hot path:** entrypoint and target scale.
- **Baseline:** measured command and output, or `source-only` with the complexity basis.
- **Findings:** location, cost class, impact at the target scale the user named (per request, and per
  day when a daily volume was given), evidence, confidence, ranked.
- **Fix:** smallest optimization with behavior risk and rollback.
- **Proof:** benchmark/profiler/test to run before and after, with the pass condition. Until the after
  run exists, label the expected gain `UNMEASURED`.

## Verify

- Every finding names its basis: measured output, code complexity, or a cited call count. A memory
  finding needs allocation or retained-size evidence, not timing alone.
- A speedup claim needs before and after runs on identical input with repeated observations, dispersion
  reported, and outputs equal. One timing, a changed input, or a noisy overlap of ranges is not a speedup.
  If the after run was not done, label the claim `UNMEASURED`.
- The top finding states the proof command and what result passes (for example "median at 100k drops
  below X ms and output hash unchanged").

## Constraints

- Run only code and data that are safe locally: no production endpoints, real customer data, or paid
  calls for profiling without approval. Put harnesses and scratch data in a task-owned temp directory,
  not the repo, and delete them afterward.
- Implementing the fix is a separate step that needs the user's request; profiling does not change behavior.
- If the evidence points to a correctness bug or a page-speed audit, stop and route it (debug,
  a website audit skill) rather than absorbing it.
