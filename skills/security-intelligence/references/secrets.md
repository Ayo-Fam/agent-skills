# Secret handling

Separate five outcomes: location detection, classification/exposure assessment, a sanitized copy, source remediation, and provider revocation/rotation. Permission for one does not imply the others. Protect values in tool calls/results, stderr, exceptions, test failures, logs and artifacts, not just the final reply. Never read a suspected credential file with a tool that prints its raw body into the conversation. Run bounded local code that emits only safe metadata.

Establish exact input/output paths and included surfaces before scanning. Git history, archives, binaries, encodings, inaccessible paths and external services are separate coverage decisions. Do not extract or traverse them implicitly. Avoid echoing arbitrary keys/path segments that may themselves contain secrets; use a safe input label and line or ordinal node location when appropriate.

Classify by context and provider evidence: secret/restricted keys, passwords, private keys, authorization/session material versus public/publishable identifiers and synthetic examples. A pattern is a candidate, not proof of validity, compromise or misuse. A real exposed credential warrants compromise response, while confirmed unauthorized use requires additional evidence. Do not test a credential against a provider without the necessary authorization.

When a sanitized artifact is requested, preserve the source and create a new named restricted-permission output. For a supported UTF-8 JSON/text file, use the packaged [file helper](redactor.md) to keep contents out of model output. It handles declared formats/patterns only. For another format or uncovered credential shape, write a narrowly scoped local transformation using its format contract and verify it without printing values; do not pretend the helper covers it. Never overwrite a source merely to sanitize a shareable copy.

Verify actual output: valid required format, removal of known synthetic/known-sensitive values, safe controls retained, source unchanged, expected output path/permissions and no content leaks in tool traces. Use local boolean/count assertions that do not display values on failure. Do not attach or publish an artifact until its applicable privacy checks pass and the user authorized that external action.

In the final answer for a sanitize/redact task, state that a clean helper run is not proof the artifact is safe to publish, and name any skipped or unsupported coverage.

For confirmed exposure, prepare the response around revocation/reissue, updating consumers, least privilege and affected-service verification. Reuse exact existing authorization; otherwise prepare concrete steps before asking for consequential provider actions. Optional history cleaning does not revoke credentials and can affect collaborators; preserve recovery and separate its authorization. Never rewrite history automatically. Keep reports to safe locations/classes/impact/coverage, never secret values or identifying prefixes.
