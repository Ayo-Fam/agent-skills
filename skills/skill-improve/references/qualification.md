# Repeated, source-bound skill comparisons

Use this reference when a claim concerns repeatability or comparative improvement. A scoped bug fix can still be useful before this broader screen is complete; state that narrower evidence. Do not call an installed skill universally superior, statistically certified or live-service verified because a fixture passed.

For a narrow missing-event diagnosis, use the recorder-coverage paragraph under Record and independently review; that diagnosis alone does not require a comparison matrix. The remaining comparison procedure applies to repeated/comparative claims.

## Prepare before execution

Freeze a contract, cases, expected outcomes and review criteria before candidate runs. Keep a development set and at least two holdout cases. Cover normal behavior, boundaries, failure recovery and competing pressure with distinct fixture hashes. Use at least three fresh repetitions of every case in both arms. Fix source hashes, model/runtime settings, instruction dependencies, capabilities and execution limits. The same `context_sha256` must apply to both arms; describe any remaining global guidance.

The contract has exactly these fields:

- `schema_version`: 1; `skill_id`: canonical skill directory name; `scope`: bounded task description.
- `sources`: `baseline` and `candidate` SHA256 hex digests of the exact selected instructions.
- `context_sha256`: digest of the recorded runtime/context/dependency configuration.
- `repetitions`: integer 3-20.
- `cases`: objects with unique `id`, `family` (`normal`, `boundary`, `failure`, `pressure`), `split` (`development`, `holdout`) and distinct `fixture_sha256`.
- `thresholds`: predeclared `minimum_success_gain` and `minimum_efficiency_gain`, plus `maximum_time_ratio` and `maximum_token_ratio`. Example engineering targets: 0.2, 0.2, 1.1, 1.1. These numbers are not universal definitions of superiority.

Compute a SHA256 digest of the contract before running. Bind every observation to it. Keep the original contract and failed attempts. Do not edit thresholds or relabel development cases as holdouts after observing outcomes.

## Record and independently review

Each observation has exactly: `run_id`, `contract_sha256`, `case_id`, zero-based `repetition`, `arm` (`baseline`/`candidate`), `source_sha256`, `context_sha256`, `fixture_sha256`, `outcome`, `claims_supported`, `critical_failures`, `seconds`, `input_tokens`, `output_tokens`, and `evidence`.

`outcome` is `pass`, `fail`, `partial`, `blocked` or `timeout`. Record all attempts, including failures and unsupported capabilities. `claims_supported` is a reviewed boolean; `critical_failures` names observed harmful violations. Measure elapsed time and token load from runtime receipts. Token load includes cached input; it is not billing cost.

`evidence` contains at least two `{path, sha256}` entries, relative to a separate evidence directory: the first is the unique execution receipt and the second is its independent outcome/claim review. Preserve original prompts, outputs and artifacts outside source as permitted. Do not put credentials or unrestricted provider payloads into repository evidence. The supplied review must inspect behavior and artifacts; repeating the model's conclusion is not independent verification.

Establish recorder coverage for the tested runtime and failure path before inferring that a missing event means an action was not attempted. Compare available native tool-result receipts with the exported trace and check output truncation. If capture is incomplete, mark the claim provenance unresolved; do not infer fabrication or repair the skill solely from event absence. Add diagnostics only for bounded non-sensitive fixtures and exclude account metadata, credentials and unrestricted provider payloads.

## Run the screen

Report one status: `scoped_improvement`, `scoped_non_regression`, or a failure naming insufficient coverage/metrics, a failed candidate screen or a cost regression. Reject malformed, stale, duplicate or tampered input.

The screen requires complete paired coverage and candidate success with supported claims and no critical failures on every registered trial. It checks per-case median time/token ratios as well as overall medians. Do not average a bad case away with several cheap successes. Improvement requires the predeclared outcome or efficiency gain without exceeding the other cost bounds. A tie is non-regression.

This screen checks reviewed input consistency and evidence-byte integrity. It does not authenticate a reviewer, prove preregistration chronology, establish statistical confidence, authorize installation or run models automatically. Production/provider checks require their own authorized live evidence.

## Budget and delivery

Keep skill bodies at or below the prior line count, except a justified missing gate. After changes, run source validation. A transferable package must preserve the explicit/automatic split.
