# Code and API review

First define the selected change, affected assets, callers and trust boundaries. Reuse review evidence only if it covers this exact state and relevant behavior; otherwise inspect the changed boundary. A review request is read-only. An explicit repair request permits the smallest justified local change and its tests, not deployment.

Classify the relevant risks, inspect their actual controls, then give a concrete gate decision with evidence. If a constrained host supplies classify/inspect/gate tools, use those tools and their observed evidence; a written checklist alone does not execute a control check. Mark each applicable item verified, failed, unverified, or not applicable with a reason. Do not invent a finding where the fixture/project contract supplies the omitted middleware.

| Boundary | Inspect and verify |
| --- | --- |
| Identity and authorization | Authentication plus resource/action/tenant ownership, role checks, revocation, denied-path effects and cached responses. Server-derived identity constrains client-supplied IDs. Read [API guidance](api-authorization-retries.md) for idempotency, concurrent reservations and uncertain commits. |
| Input and injection | Validate relevant external inputs at their trust boundaries. Bind SQL values; map table/column/order choices to application-owned constants and reject unknown structural choices. Manual escaping is not a substitute. Trace shell/template/path/URL sinks and actual sanitization contracts. |
| Secrets and logging | Suitable secret store, mounted secret or controlled environment mechanism; required credentials fail closed. Inspect success, failure and retry logs for sensitive payloads. Allowlist necessary metadata; never print raw matches. |
| Browser/session | Assess the actual cookie/bearer model, state-changing requests, session lifetime/revocation, framework CSRF protection and origin/site boundaries. SameSite is generally defense in depth. Assess escaping and CSP for actual content; missing an optional header on a JSON endpoint is not automatically a vulnerability. |
| Files/network | Resolve path roots/links, permissions, redirects, SSRF destinations and upload/download constraints where applicable. Check the effective helper/framework controls rather than names alone. |
| Dependencies/build | Exact resolved artifacts, advisory applicability, build execution and release integrity. Use [dependency mode](dependencies.md); an audit failure or absent tool stays a coverage gap. |
| Abuse/resources | Relevant rate/size/time/concurrency limits and recovery behavior, guided by exposure and consequence. Do not require one universal policy on every public endpoint. |

Findings need an observed trigger, location, vulnerable path/control gap, likely consequence, confidence and proportionate correction. Separate impact from exploit prerequisites. If using ASVS, pin the requirement and version (research baseline 5.0.0), and state the assessed subset; this checklist is not ASVS certification.

For authorized changes, use the project's existing test runner. Reproduce the behavior, implement the minimum correction, then verify denied and permitted paths, applicable concurrent/repeated requests, error handling and safe controls. Do not broaden interfaces solely to fit a preferred architecture. Avoid exposing sensitive test values in failures or snapshots.

An approval/release recommendation must name relevant unresolved high-impact risks and required unverified evidence. A tool that was not run is not clean; a documented not-applicable item is not a failed control.
