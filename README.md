# Agent skills

Skills for coding agents: short, tested procedures an agent loads when a task
calls for them. They follow the [Agent Skills](https://agentskills.io) format,
so they work in Claude Code, Codex, Pi and other harnesses that read it.

Each skill is one folder under `skills/`. `SKILL.md` holds the instructions;
`references/`, `scripts/` and `templates/` hold what it reads or runs on demand.

## Use one

Copy the folder into the place your harness reads skills from.

| Harness | For every project | For one project |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex, Pi and others | `~/.agents/skills/` | `.agents/skills/` |

```sh
git clone https://github.com/Ayo-Fam/agent-skills
cp -R agent-skills/skills/debug ~/.claude/skills/
```

Install only what the work needs: every skill an agent can see adds its
description to each session. Skills marked "by name only" never load on their
own; ask for them by name. `secret-scrubbing` uses a helper that ships in
`security-intelligence`, so install the two together.

## Skills

<!-- SKILLS:START -->
27 skills.

| Skill | What it is for | Invoked |
| --- | --- | --- |
| [`ai-image`](skills/ai-image/SKILL.md) | Generate still images (product shots, social posts, thumbnails, banners, mockups, textures). Not for video (ai-video), or logo and identity design (a design skill). | automatically |
| [`ai-video`](skills/ai-video/SKILL.md) | Generate new video with an account-verified provider: model choice, prompting, polling and taste review. Not for stills (ai-image) or editing (video-produce). | automatically |
| [`apple-build`](skills/apple-build/SKILL.md) | Build, change or debug native SwiftUI iOS/macOS apps (SwiftData, concurrency, StoreKit, xcodebuild). Not test triage alone. Use it over plugin build skills unless one is named. | automatically |
| [`architecture-review`](skills/architecture-review/SKILL.md) | Read-only review of code organization, boundaries, coupling, test seams, and scale or launch risks. Excludes architecture design from scratch, refactoring, and website audits. | by name only |
| [`ast-validation`](skills/ast-validation/SKILL.md) | Validate or make structure-aware edits to data and config files (JSON, YAML, TOML, schemas, manifests) with a real parser and schema, or read a parser or schema failure. Not for ordinary code edits or runtime QA (a QA skill). | automatically |
| [`blast-radius`](skills/blast-radius/SKILL.md) | Assess evidenced downstream risks of a small diff or risky refactor. Excludes destructive-operation approval, root-cause debugging, and broad code-quality review. | by name only |
| [`books-cutover-reconciliation`](skills/books-cutover-reconciliation/SKILL.md) | Prove books system-of-record cutover and reconciliation across QBO, Zoho, AP, and opening balances. The agent proposes; it executes a write only when the owner explicitly authorizes that step. Excludes tax advice and receipt filing. | by name only |
| [`code-intelligence`](skills/code-intelligence/SKILL.md) | Explicit-user-only How/Why explanations: trace current source execution or recover decision rationale with citations. Excludes concept lessons, debugging, refactoring, and external research. | by name only |
| [`code-profiler`](skills/code-profiler/SKILL.md) | Rank performance bottlenecks (slow function, endpoint, job, render path, N+1, memory growth, scale cliffs) by measured or complexity evidence. Use for slow code or /code-profiler. Not for Core Web Vitals or page speed (a website audit skill), refactors (refactor), crashes or wrong output (debug), structure review (architecture-review) or platform profilers for SwiftUI, iOS traces and Android. | by name only |
| [`code-review`](skills/code-review/SKILL.md) | Review a diff or PR, read-only, for defects and spec gaps. Not for security (security-intelligence), redesign (architecture-review), downstream-risk proof (blast-radius) or shipping (a release pipeline). | automatically |
| [`data-migrate`](skills/data-migrate/SKILL.md) | Plan and perform existing-data or live-schema migrations with tested recovery, dry runs and reconciliation. Excludes fresh schemas and ad hoc queries. | by name only |
| [`debug`](skills/debug/SKILL.md) | Diagnose a defect, regression, build failure, crash, flaky or cross-system failure, or why something happened. The fix itself follows tdd-workflow. Not for n8n executions or Xcode and SwiftPM test triage. | automatically |
| [`doc-writer`](skills/doc-writer/SKILL.md) | Write verified technical and long-form documentation - README, API reference, architecture docs, user guides, SOPs, and code comments with tested commands/examples. Use when the user explicitly asks for documentation or /doc-writer. NOT for short-form marketing/email copy, content planning, or automatic docs on every code task. | by name only |
| [`ingest-reel`](skills/ingest-reel/SKILL.md) | Download one chosen video/reel URL or file and turn it into a checked transcript or lesson notes. Not for making or editing video (ai-video, video-produce). | automatically |
| [`model-router`](skills/model-router/SKILL.md) | On explicit request only, recommend generic model tier and reasoning effort by task difficulty, risk and total correction effort. No model switching, provider selection, prompt/agent design or non-model routing. | by name only |
| [`piv-execution`](skills/piv-execution/SKILL.md) | Plan, implement and verify a non-trivial change: state scope and proof first, finish only on observed checks. The plan-and-proof wrapper; behavior changes inside it follow tdd-workflow. Not for questions, status or trivial edits. | automatically |
| [`quick-grill`](skills/quick-grill/SKILL.md) | Short interview before drafting a new capability, product or feature, or on \"grill me\". Not for fixes, refactors, copy edits, settled scope or opt-outs. Not a new app's full spec. | automatically |
| [`refactor`](skills/refactor/SKILL.md) | Apply one named refactoring pattern while preserving behavior and proving it with tests. Excludes bug fixes, new features, and mixed-pattern invocations. | by name only |
| [`repo-consolidate`](skills/repo-consolidate/SKILL.md) | Bring one Git repository to a single source of truth: check a handoff's claims, sync every machine's clone with GitHub, and land, archive or delete stale branches and worktrees. Not for reviewing a diff (code-review) or shipping one change. | automatically |
| [`research`](skills/research/SKILL.md) | Source-cited external research, technical comparisons, contested claims, and demand validation or positioning for a decision. Not for competitor, keyword or campaign research (a growth-research skill). | automatically |
| [`reverse-engineer-anything`](skills/reverse-engineer-anything/SKILL.md) | Reverse engineer shipped binaries, apps, APKs, firmware, WASM or captures with REA. Not for source repos (use normal repository tools) or your own bugs (debug). | automatically |
| [`search-first`](skills/search-first/SKILL.md) | Find suitable existing code, packages, tools, or integrations before custom implementation. Record adoption tradeoffs; excludes business research, knowledge routing, and unjustified dependency stacking. Not external research without a build decision (research). | automatically |
| [`secret-scrubbing`](skills/secret-scrubbing/SKILL.md) | Find secrets in named logs, configs or artifacts before sharing, and make a sanitized copy when asked. Not vulnerability review (security-intelligence). | automatically |
| [`security-intelligence`](skills/security-intelligence/SKILL.md) | Explicitly requested security work: code/API authorization review, scoped vulnerability scans, dependency and advisory risk, local secret detection/redaction, and careful consequential operations. One entry with five internal modes; preserves inspection versus repair, private-data boundaries, existing approval, and verified outcomes. | by name only |
| [`skill-improve`](skills/skill-improve/SKILL.md) | Repair or audit an existing skill by tightening its instructions and checking the result. Use when a skill misfires, is vague, or adds unnecessary work, or /skill-improve. NOT for creating a new skill or editing non-skill files. | by name only |
| [`tdd-workflow`](skills/tdd-workflow/SKILL.md) | Use when implementing or changing observable behavior, including a reproduced bug fix, or when retrospectively verifying existing behavior. NOT for documentation-only edits, generated output, or routine nonbehavioral configuration changes. Diagnosis first: debug. | automatically |
| [`video-produce`](skills/video-produce/SKILL.md) | Produce finished video through AI generation, FFmpeg assembly, formatting, and packaging. Publishing is approval-gated. Excludes raw clip generation, deterministic rendering, and retention strategy. | by name only |
<!-- SKILLS:END -->

## Check

```sh
python3 scripts/check.py
```

It checks each skill's name and description, every relative link, and the list
above. `python3 scripts/check.py --write` rewrites the list.

## Licence

[MIT](LICENSE). Material adapted from other projects is credited in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and in the skills that use it.

## Local verification

See [E.D.I.T.H. checks](docs/EDITH.md) for local setup and pull request verification.
