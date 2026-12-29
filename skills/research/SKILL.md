---
name: research
description: "Source-cited external research, technical comparisons, contested claims, and demand validation or positioning for a decision. Not for competitor, keyword or campaign research (a growth-research skill)."
user-invocable: true
argument-hint: "[topic-or-question] [market|technical|docs|deep|trend]"
---

# Research - if you didn't fetch it this run, it isn't a finding

Detect the type, gather breadth-first across live sources, cite every claim. Use this runtime’s available web search and page retrieval (including a browser). If live sources
cannot be searched or opened, state the access gap; never call a memory-only answer research.

## Type detection

Pick the FIRST row whose trigger matches; none match → **Deep**.

| Question contains | Type | What runs |
|---|---|---|
| "competitors", "market", "landscape", "pricing of" | **Market** | demand validation or positioning for a decision; competitor, keyword and campaign research and market sizing belong to a growth-research skill |
| "compare", "vs", "which is better", "X or Y" | **Technical** | side-by-side matrix across shared criteria |
| "how does X work", "docs for", "API for", "example of" | **Documentation** | official docs + code examples + community |
| "what's trending", "industry report", "state of" | **Trend** | recent web scan + directional signals |
| anything else / "research X thoroughly" | **Deep** | multi-source comprehensive + cross-verify; one contested question → Depth mode |

## Steps

1. **Frame** - identify the distinct claims and decisions to support. Keep decomposition proportional
   to the request; preserve the agreed scope and state any genuine evidence gap.
2. **Search (every mode)** - run a targeted live search before fetching, even for a known authoritative URL (it surfaces
   newer versions, errata and contrary evidence); outside Depth mode go breadth-first. Assess source independence, not count.
   For substantial independent subqueries, use authorized read-only research agents when useful;
   merge their evidence and inspect disagreements rather than treating parallel output as consensus.
   - Search dry → widen by ladder: drop qualifiers → synonyms → broader parent term → query a known
     authority directly. Four rungs dry → report "no current sources found for X", state what you
     tried, and fabricate nothing.
3. **Scout then fetch** - rank by [source grade](references/source-grading.md) and trace every
   statistic to its origin; open the top 2–3 sources first, then fill gaps. Unfetchable (403/timeout/paywall) → retry once →
   web-archive copy → search the title for a mirror → cite the snippet flagged "full text unavailable".
4. **Synthesize per type** (below).
5. **Cross-verify** - seek independent corroboration where the consequence and claim warrant it.
   A controlling primary source may settle its own contract; name single-source limits without
   automatically calling it unverified. Resolve contrary evidence by method, authority and applicability.
6. **Recency check** - record dates/versions and verify changeable facts now. An older standard may
   still govern; a recent page may still be wrong or irrelevant. Do not use an arbitrary age cutoff.
7. **Write the output.**

**Per-type synthesis:**
- **Market** - demand and positioning evidence for the decision, with coverage gaps stated. Use a strategic framework only when it answers the question.
- **Technical** - the requested viable options compared on matching relevant dimensions, with unknowns stated and any recommendation tied to the actual use case. Do not invent an option to meet a count.
- **Documentation** - the documented contract and applicable version; include an example when useful and distinguish executed code from an untested illustration.
- **Trend** - directional signals with dates, separating confirmed shifts from hype and
  cycle-dependent claims from behavioral constants - platforms change; fear, greed, and trust
  dynamics do not, so anchor forecasts on the constants.
- **Deep** - structured by sub-topic, with an executive summary and any material open questions.

## Depth mode (one contested question)

When the task is a single decidable question needing primary-source depth, go depth-first after the step 2 search:
- **Evaluate evidence for the claim:** examine authority, directness, independence, method and
  contrary evidence. Transactions may support purchasing behavior but cannot settle an API contract;
  official implementation evidence may be decisive for that contract. Volume does not repair weak methods.
- **Use a strategic lens only when it fits the question**, such as:
  Porter's Five Forces (industry rivalry), PESTLE (macro), Jobs-to-be-Done (buyer motivation),
  Value-Proposition Canvas (offer/customer fit).

Choose evidence by claim: authority, independence, directness, method, date sensitivity and contrary results. Fixed source counts/age cutoffs do not replace judgment; older canonical standards remain useful when still applicable.

## Output contract

Markdown report - chat, or a file if the user named a path:
- **Title + meta** - `# Research: [topic]` · date · type · source count.
- **Key findings** - numbered; each ends with a `[Source](url)`.
- **Detailed analysis** - by sub-topic (Technical/Market embed their comparison matrix).
- **Recommendation** - only when asked for a choice, decision or advice, tied to the actual use case; states its basis
  (measured | primary-source | corpus-rule | inference), a confidence capped by that basis, and the falsifier - the evidence
  that would change it. Otherwise list only material open questions, if any.
- **Sources** - every URL with reliability (high/medium/low) + date.

## Verify (before returning)

- **Evidence coverage** - each material claim has suitable support and named limitations; no padding to hit a count.
- **Citation per claim** - every key finding carries a URL to its traced origin; vendor-page statistics
  appear only as attributed claims, synthetic compendia not at all. Uncited → cite it or delete it.
- **Currentness** - dated/versioned sources are applicable; changed facts were checked against current evidence.
- **Comparison completeness** (Technical/Market) - every option scored on every dimension, no blanks.

## Constraints

- NEVER answer from training memory alone.
- NEVER treat source count as verification; state what a controlling source establishes and what remains uncertain.
- NEVER cite a source you didn't open, or promote a blog claim to fact when no primary source exists.
- NEVER drop the date on a versioned, priced, or status claim.
- NEVER expand scope into implementing or editing code - research reports, it doesn't build.

## Scope and routing details

Deep research across live sources - technical comparison, documentation, trend, or broad multi-source investigation; breadth-first by default, with a depth mode for one contested question (claim-appropriate evidence assessment; a strategic lens only when useful). Every claim cited and cross-verified. Use when researching a topic, comparing options, finding how something works externally, fact-checking a contested claim, or applying a strategy framework to primary data, or /research. NOT for one named competitor, bounded market sizing or keyword-to-brief work (use a growth-research skill), NOT for searching this codebase.
