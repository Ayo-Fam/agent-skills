---
name: secret-scrubbing
description: "Find secrets in named logs, configs or artifacts before sharing, and make a sanitized copy when asked. Not vulnerability review (security-intelligence)."
---

# Overview

This is the direct entry for detecting secrets in named artifacts and making sanitized copies, including for diagnostic and artifact callers; broader security review belongs to security-intelligence. Reuse the user's scope. Detection, sanitized-copy creation, source remediation, provider rotation and external publication are separate actions; do only what was asked.

Deliverable: a findings report (file, line or ordinal, class, public/placeholder/likely-secret call, coverage and gaps) with no secret values or prefixes, plus, only when requested, a new restricted sanitized file with its verification result.

## Detection

- Scope is the exact files named. Git history, archives, binary or encoded data and linked targets are in scope only if the user names them; otherwise list them as not covered.
- Read bytes locally (grep -c, line numbers, scripts that print counts). Never print raw files, matches, snippets or exception payloads, and never echo a value to confirm it.
- Classify each hit: passwords, private keys and authorization/API/session material are secret. Known public identifiers (for example Stripe pk_ keys), placeholders and synthetic examples are not; a variable name alone decides nothing. A match is not proof of a live credential or compromise.
- State coverage honestly. No-match means only that the checked patterns were absent, never that the file is clean.

## Redaction

- Report locations, classes and coverage only, one line per finding or change, each with a location the reader can find: the line number, or for JSON the key path. Name the key unless the key name itself would reveal a secret; then use a safe label plus line or ordinal.
- Sanitized copy: never edit the source. Run the helper from the sibling security-intelligence skill, resolving its path relative to this skill's folder (check with ls first):
  `python3 <this skill folder>/../security-intelligence/scripts/redact.py --input <abs> --format json|text --output <new abs> --report <new abs>`
  Pick `json` only when valid JSON output is required and the input is JSON; otherwise `text`. Paths must be physical (no symlinks or `..`), parent dirs must exist, outputs must not exist. It handles one UTF-8 file up to 2 MiB and a finite pattern list ([contract](../security-intelligence/references/redactor.md)); for example `OPENAI_KEY=...` without a listed prefix passes through.
- If the helper is absent or the format is unsupported, make a scoped local transformation to a new 0600 file, or report the surface as unsupported. Missing tooling is never a clean result.
- Verify the output with local boolean or count checks that never print expected or actual values. Pass only if all hold: each known sensitive value is absent from the output; the required format still parses; safe controls (public ids, placeholders) are still present; the source is byte-identical to before (hash compare); output mode is 0600. Also confirm tool stdout/stderr and your final answer contain no value.
- Where the helper's patterns may have missed something, run a second local scan of the output for unmatched credential-like names and report any residue as a gap.
- Changing a redaction workflow: test with synthetic canaries plus a negative control; never real credentials.
- A confirmed real exposure needs revocation or reissue and consumer verification by the owner under their authorization; removing history does not revoke it. Recommend it; do not rotate, rewrite history or publish automatically.
