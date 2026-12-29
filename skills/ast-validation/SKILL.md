---
name: ast-validation
description: "Validate or make structure-aware edits to data and config files (JSON, YAML, TOML, schemas, manifests) with a real parser and schema, or read a parser or schema failure. Not for ordinary code edits or runtime QA (a QA skill)."
---

# Overview

Use it when validating JSON, schemas, manifests or generated runtime configs, or when a parser or schema error needs interpreting. A request to validate is not a request to implement a validator.

## Structured Parsing

1. **Parse first.** Read the artifact with the format's native parser (`python3 -m json.tool`, `node -e 'JSON.parse(...)'`, the project's YAML or TOML loader) before any semantic claim. Never judge structure by string matching.
2. **Edit through the structure.** When changing a structured file, parse it before the edit and stop on a parse failure. Make the change on the parsed structure or a syntax-aware path, not a blind text replace, so keys change and lookalike text inside values and comments does not. Parse it again after.
3. **Use the project's schema and dialect.** Validate against the schema the project already has, in its declared dialect or the validator's default. Do not impose a new dialect on an existing artifact; choose a modern one (2020-12) only for a new schema.
4. **Reuse, do not build.** Use the installed parser and the project's existing validators. Do not install a dependency, write a replacement checker, or present an ad hoc subset check as full validation without separate authority to implement one. When the needed capability is absent, that step is unexecuted: name the blocker. Facts read directly off the document may be reported as exactly that inspection, never as schema or semantic validation.
5. **Keep three verdicts apart:** parse validity, schema validity and cross-field semantic validity. A parser accepting the document does not establish that required fields, references or invariants are valid. Semantic checks use declared invariants or independent expected evidence, not rules invented from coincident fields.
6. **A failed root or shape contract makes the artifact invalid.** Do not call it consistent or validated from facts read off a child element; report those only as scoped observations.

## Output

Three lines, each with the command that produced it: parse verdict, schema verdict, cross-field verdict. A verdict is `valid`, `invalid` with the exact errors, or `not run` with the blocker. For an edit, add the before and after parse results and what changed.

## Verification

Report parser success or exact validation errors from the observed command, and name every step that was not executed. An absent, empty or failed validator run is unknown, never a pass. Done when each of the three verdicts is backed by an observed command or marked not run, and, for an edit, the artifact parses after the change.
