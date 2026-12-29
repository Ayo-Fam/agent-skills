---
disable-model-invocation: true
name: doc-writer
description: "Write verified technical and long-form documentation - README, API reference, architecture docs, user guides, SOPs, and code comments with tested commands/examples. Use when the user explicitly asks for documentation or /doc-writer. NOT for short-form marketing/email copy, content planning, or automatic docs on every code task."
user-invocable: true
argument-hint: "[document-type] [topic]"
---

# Document Writer - accurate first, polished second

Ground technical claims in code, documentation or behavior you actually inspected. Omit unsupported
claims; when a missing fact is necessary for the reader's task, state the limitation explicitly.

## Process

1. **Research** - read the actual source (code, official docs); use `research` when the topic needs
   current or external facts. Keep a list of what you verified and what you could not. Versions,
   prices and APIs are never answered from training memory.
2. **Outline** - pick the document type from the reader's need (see Document types). Infer scope
   from the request and repository; ask only when audience or deliverable cannot be inferred and the
   answer changes the document.
3. **Draft** - one audience per file. Technical vs non-technical sets depth and jargon; if unclear,
   infer from the document type and state the assumption.
4. **Fact-check** - trace every technical claim to a source you read; mark the rest unverified.
5. **Polish** - instructions are commands with the condition first; one thought per sentence; real
   symbols, paths and commands instead of synonyms; cut filler and invented metaphors.
6. **Format** - use the requested format; add navigation or an overview only for long documents.

## Document types

Choose by the reader's need (Diataxis), then keep to that mode:

- **Tutorial** (learn by doing) - must reach its outcome from documented prerequisites on a clean
  start. A command that works only because the author already has credentials, config or state
  fails review.
- **How-to or user guide** (solve a known task) - the task steps plus necessary setup and recovery.
- **Reference** (look up facts) - signature/endpoint, inputs, outputs, errors, auth and version
  notes, one executed or inspected example. No tutorial walkthrough required.
- **Explanation, technical or architecture doc** (why and how it fits) - context, components, data/control flow, decisions and trade-offs.
- **README** - read [the repository README reference](references/repo-readme.md) first.
- **SOP** - purpose, scope, responsibilities, steps, exceptions.
- **Code comments** - state the non-obvious invariant or reason; never narrate syntax.

Whitepapers and case studies: use the structure the user supplies; otherwise problem, evidence,
conclusion, and take every result or testimonial only from material the user provided.

## Output

Deliver the document in the requested format. Write it to disk only when a path or file is implied,
and report the absolute path. Final report: what was written, which commands/examples were run
versus inspected only, and each unverified claim or limitation. For HTML or PDF, use existing
document tooling and inspect the rendered result before claiming layout quality.

## Verify

- Every API signature, flag, behavior or stat traces to code or docs you read, or is marked
  unverified. Pass: no unmarked claim lacks a source.
- Run each safe, local example in a disposable copy or task-owned temp dir; pass when its observed
  output matches what the document states. Syntax-only checks do not count.
- Check relative links, anchors and referenced paths exist.
- Prose check: one document mode, unambiguous "it/this", no filler, no formulaic AI phrasing.

## Constraints

- Never execute an example with side effects (production deploys, deletes or DROPs, outbound
  email/messages, paid or external calls, credentialed access). Inspect it, document it, and label
  its behavior unverified. Do not ask approval for safe examples.
- Do not install packages or browsers to run an example or renderer; a missing tool is a stated
  limit. Do not modify the project's source or tooling for a docs request; requested code comments are the one source edit, and they change no behavior.
- A README, setup steps or env example present a command or variable as working only if it was
  observed working in this repository; one that could not safely be run is still documented but
  labelled unverified. Troubleshooting notes record only problems actually hit.
- Do not invent examples, statistics, benchmarks, citations or missing templates.
- Never echo a suspected credential; cite file and line and redact the value.
- Keep a narrow documentation request narrow: no unrelated diagrams, assets or rewrites.
