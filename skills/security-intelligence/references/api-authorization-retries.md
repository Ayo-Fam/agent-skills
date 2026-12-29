# API authorization and retries

Use this bounded procedure when reviewing API reads, state changes or retrying clients. Inspect
the existing stack's controls before recommending another mechanism. These are engineering
checks, not new approval rules or a guarantee that every endpoint needs idempotency storage.

## Plan

Identify the authenticated principal, resource, permitted action and tenant boundary. Trace
caller-supplied IDs through handlers, helper contracts, queries and cached responses. Define
expected behavior for unauthorized access, simultaneous requests and unknown operation outcomes.
Read current official provider documentation when behavior depends on an external API.

## Inspect and implement

- Authentication does not establish ownership. Check resource/action authorization before reads,
  writes and replaying cached responses; server-derived identity must constrain client IDs.
- For operations requiring at-most-once effects, trace retries after a response is lost. A timeout
  can occur after commitment. Preserve a stable operation key, use provider-supported deduplication
  or reconcile the outcome; do not blindly repeat a non-idempotent state change.
- Trace two simultaneous requests past the same existence check. An in-memory check followed by
  an awaited effect and later cache insertion does not reserve an operation atomically. Reuse a
  transaction, unique constraint or existing provider primitive where available. Define pending,
  completed and failed outcomes without claiming universal exactly-once delivery.
- Bind deduplication identity to the authorized principal/tenant, operation and canonical payload
  fingerprint. Reject key reuse with a changed payload; revalidate access before returning a
  stored result. Inspect helper guarantees rather than inferring them from a reassuring name.
- Bound retry attempts and elapsed time; distinguish transient failures from authorization and
  validation failures. Add backoff/jitter only when appropriate to the actual client contract.
- Log allowlisted operational metadata. Exclude authorization headers, credential values and
  sensitive request bodies from both successful and failed attempt logs.

## Verify

Use isolated fixtures for another user's resource, cross-principal replay, same-key changed input,
two concurrent calls, and failure after commitment. Assert denied access has no effects, permitted
replays have one effect, conflicts are rejected and logs exclude sensitive input. Include a safe
control so the review does not flag correctly scoped atomic behavior as defective.

Report a concrete trigger, affected line, consequence and fix for each observed gap. Distinguish
inspected code from executed checks; do not report omitted middleware as absent when the fixture
contract explicitly supplies it. An unmet proof requirement stays unverified.

## Primary evidence

Reviewed 2026-10-10; verify provider-specific behavior when used.

- OWASP object-level authorization: <https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/>.
- HTTP retry semantics: <https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2>.
- OWASP logging guidance: <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>.

The atomicity and fingerprint checks are design recommendations of this skill for the stated at-most-once
contract; they are not claims that HTTP defines a universal idempotency-key protocol.
