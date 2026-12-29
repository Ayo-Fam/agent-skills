# Review result gate

Use for executable cases with independently established expected outcomes. Create the expected
packet from the requirements and an independent oracle before reviewing the observed packet.
Do not let the reviewed implementation or reviewer rewrite the expected packet to obtain a pass.

Both UTF-8 JSON files have this closed shape, with unique case IDs and JSON values:

```json
{"schema_version":1,"cases":[{"id":"example","value":{"required":1,"observed":0,"verdict":"mismatch"}}]}
```

Values can describe actual test results or a reviewer's required/observed/verdict records. Express
non-JSON values with explicit descriptors, such as `{"throws":"RangeError"}`. JSON numbers
must be integer literals in the safe range -9007199254740991 through 9007199254740991;
fractional/exponent tokens and negative zero are rejected. Encode exact decimals, larger integers
and signed zero as strings or explicit descriptors in both packets. This prevents parsing from
rounding distinct outcomes into a false match; it does not recover precision already lost by a
producer. Use the same independently agreed representation in both packets.

Case IDs are 1-128 ASCII characters: start with a letter or digit, then use letters, digits,
underscore, dot, colon, slash or hyphen (`^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}$`).
Use stable identifiers such as `invoice-1`; keep human-readable labels inside `value`.

Inputs are limited to 1 MiB each, 1-512 cases, and value nesting depth 16. Object member names
must be unique, including escaped spellings of the same name. Object key order is irrelevant;
array order and value types are significant. Include all cases;
missing/extra IDs, extra packet or case fields, unsupported values, invalid UTF-8 and malformed JSON
are invalid. Additional properties inside a value are compared as data and cause a mismatch when
unexpected. Do not put free-form explanations into a structured review response unless the expected
contract includes them.

From this skill directory, run:

```sh
node scripts/compare-results.mjs --expected /absolute/expected.json --observed /absolute/observed.json
```

Exit 0 means every supplied record matches, not that the reviewed subject is defect-free:
an expected record may itself describe a defect. Exit 1 means a value differs, and 2 means invalid or
unavailable input. The command reads regular files only, writes no files, and reports the input
hashes and every comparison. It does not run the subject, contact a provider, authorize actions,
or establish that the expected packet is correct. Preserve mismatches; never turn a rejected or
unfinished model response into a passed review. Present only verified comparisons as findings.
