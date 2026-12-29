> Reference for `doc-writer`: use this procedure for repository README work.

# Repository README - help the reader reach a first useful result

Inspect the actual repository before explaining it. Preserve suitable existing documentation and
project conventions; a README request does not imply an architecture rewrite, new assets or publishing.

## Map the reader's task

- Identify whether the repository is an application, service, library or CLI, and who the README serves.
- Read the existing README, entry points, package/tool configuration, safe environment example,
  relevant tests and release/license sources. Use `rg --files` for a bounded file inventory.
- Establish what the software does, the supported installation path and a minimal successful use.
  Resolve contradictions from the owning source; do not present intended behavior as implemented.

## Build a useful entry point

Lead with the concrete purpose, prerequisites and a first useful example. Add configuration,
verification, troubleshooting, contribution/support and license information where relevant. There
is no required external template or checklist: adapt this outline to the repository and audience.

Keep the README skimmable. Link existing detailed references instead of duplicating them. Move
substantial detail only when needed and within scope; preserve links and documented entry points.
For distinct audiences, provide clear routes to the information each needs. Do not promise a setup
time unless measured under stated conditions, or force every project into three commands.

## Explain relationships when a visual helps

Use a diagram when it clarifies a relationship, sequence, state transition or schema that prose
alone makes difficult to follow. Prefer a maintainable text source such as Mermaid when the target
surface supports it; preserve a suitable existing format. Do not require a diagram for every repo,
a fixed diagram count, or a social-preview asset unless the task calls for it.

Use observed module/service names and labeled connections. Split an unreadable graph into a clear
high-level view and relevant detail. Do not rely on color alone. Every connection must be supported
by inspected code/configuration; an unresolved connection stays a named evidence gap.

## Verify the reader's path

1. Check documented commands and paths against the actual project. Execute safe examples in a
   disposable copy using the existing dependencies and configuration; protect the original files.
   Inspect consequential examples without executing them unless that action is authorized.
2. Validate diagrams with the project's existing renderer when available. Keep scratch output in a
   task-owned temporary directory. A missing renderer is a rendering limit, not permission to
   install browsers/packages or silently change repository tooling.
3. Check relative links, anchors and required prerequisites. Confirm that the example's output and
   troubleshooting steps match observed behavior; syntax checks alone do not prove a working guide.
4. Inspect badges and status/performance claims against current source or actual checks. A workflow
   file proves that a workflow exists, not that it passed. A version number alone does not prove
   production readiness. Omit decorative proof claims that have no reliable source.
5. Review for sensitive data without echoing suspected credentials. Report file/line locations and
   redact values; a pattern scan cannot prove the complete absence of secrets.

Deliver the requested README and any necessary in-scope supporting changes. State which commands,
links and rendering checks actually ran, and any material gaps. Keep unverified internal assumptions
out of the reader's instructions; explain a limitation only when it affects their task.
