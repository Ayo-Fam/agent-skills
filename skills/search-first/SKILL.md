---
name: search-first
description: "Find suitable existing code, packages, tools, or integrations before custom implementation. Record adoption tradeoffs; excludes business research, knowledge routing, and unjustified dependency stacking. Not external research without a build decision (research)."
user-invocable: true
argument-hint: "[capability you need]"
---

# Search-first - adopt before you build

Systematizes "search for existing solutions before implementing". The failure this skill prevents:
writing a bespoke utility while a maintained library, MCP server, or existing skill already does the
job. It pairs with [piv-execution](../piv-execution/SKILL.md) - research evidence feeds the plan before non-trivial
implementation.

## Trigger

- Starting a feature that likely has existing solutions
- Adding a dependency or integration
- About to create a new utility, helper, or abstraction
- The request is "add X functionality" and X sounds generic

## Workflow

0. **Tool-availability preflight** - check which search channels actually exist in this session
   (repo search, package manager, MCP tools, skill catalog, web/GitHub). Report skipped channels
   honestly; never claim a search you could not run.
1. **Need analysis** - define the capability, the language/framework constraints, and the smallest
   interface that would satisfy it.
2. **Parallel search** - repo first (search/glob through relevant modules and tests), then package
   registries, then MCP servers, then the skill catalog, then GitHub for maintained OSS.
3. **Evaluate** - score each candidate 0-10 (10 best) on each of: functionality fit, maintenance,
   community, docs, license, and dependency weight.
4. **Decide** - adopt, extend, compose, or build (matrix below).
5. **Implement** - install/configure the adopted path, or write minimal custom code informed by the
   research.
6. **Verify the adoption** - exercise the adopted tool once on a representative case and record
   the observed output (what was run, what it actually produced). Pass = the recorded output shows
   the capability satisfying the defined need; a failure reopens the decision (extend, compose,
   or build) instead of shipping on promise alone. If install is not approved, end as
   "recommendation delivered, adoption unverified".

## Decision matrix

| Signal | Action |
|---|---|
| Exact match, well-maintained, permissive license | **Adopt** - use directly |
| Partial match, good foundation | **Extend** - thin wrapper only |
| Several weak matches | **Compose** - combine small pieces |
| Nothing suitable found | **Build custom** - cite the search that proved the gap |

## Examples

- **Markdown dead-link checking**: need is "check docs for broken links"; a registry search finds a
  maintained linter rule (score 9/10) - adopt it, zero custom code.
- **HTTP client with retries**: registries already provide proven clients with retry options -
  adopt one instead of writing a resilience wrapper around a bare client.
- **Config-file validation**: a schema validator CLI plus one project-specific schema beats a
  custom validation layer - adopt and extend.

## Anti-patterns

- Jumping to code without searching the repo first
- Reporting "nothing found" when a channel was simply unavailable - name the skip
- Wrapping a library so heavily it loses its benefits
- Installing a massive package for one small feature

## Constraints

- Recommending a candidate is not authority to install it. Do not run an installer, edit a manifest or lockfile, or enable an MCP server (it executes code) without the user's approval or a request that already covers it; present name, version, license and supply-chain exposure (maintainer, install scripts, transitive count) first, and weigh maintenance and migration cost against the reuse benefit.
- Search queries sent to registries, GitHub or the web must be generic capability terms; never include private source, repo or customer names, or credentials.
- Do not copy code from a candidate whose license is missing or incompatible with the project; list it as rejected instead.

## Output contract

- State which channels were searched and which were skipped (and why).
- Every adopt/extend/compose/build decision carries its scoring evidence: the matrix scores for each candidate considered, including a candidate known only from memory (labelled unverified).
- If the outcome is "build custom", include the research evidence justifying the gap in the plan or
  response.

---

Adapted from ECC `search-first` (github.com/affaan-m/ECC, MIT license, v2.2.0).

## Scope and routing details

Research-before-coding workflow - search the repo, package registries, MCP servers, the skill catalog, and GitHub for existing solutions before writing custom code, then adopt, extend, compose, or build from scored evidence. Use when starting a feature that likely has prior art, adding a dependency or integration, or when about to hand-roll a utility, helper, or abstraction. NOT for market or business research, NOT for knowledge-source routing, NOT permission to stack heavy dependencies for one small feature - every adoption carries its decision-matrix evidence.
