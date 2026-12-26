# uiMOS optional local helpers

Run examples from the skill directory. Use these helpers only when useful; ordinary design work does not require Python.

`uimos_check.py` uses Python 3.9+ standard-library modules. It reads named local JSON files and writes results to standard output. It does not access the network, install packages, modify files, evaluate retrieved instructions, or verify a product's overall accessibility. Quote color arguments so a shell does not interpret `#` as a comment.

## Contrast

```sh
python scripts/uimos_check.py contrast '#000' '#fff'
python scripts/uimos_check.py contrast '#767676' '#ffffff' --threshold 4.5
```

Only opaque `#RGB` and `#RRGGBB` are accepted. Alpha, CSS functions, named colors and malformed values are rejected. The threshold defaults to 4.5 and must be finite within 1..21. The calculation linearizes sRGB channels using the 0.04045 breakpoint, computes relative luminance and compares the unrounded ratio directly with the selected threshold. Python floating-point arithmetic is used; no rounded display value controls the decision.

Formula and threshold interpretation: [VIS-013, W3C Understanding Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), read 21 October 2026. This is a calculation for two supplied colors. It does not select the applicable criterion, determine text size, composite transparency, inspect images/gradients, or examine rendered states. A passing result is not full WCAG conformance or an accessibility audit.

## Palette

```sh
python scripts/uimos_check.py palette '#d62728' '#2ca02c' '#0072B2'
```

Use this for chart series, map classes and status colors that must be told apart. It takes 2..20 opaque colors, simulates full-severity protan, deutan and tritan vision, and reports for each pair the smallest remaining distance and the view it occurs in. The `contrast` command cannot answer this: tab10 red/green has a higher contrast ratio than Okabe-Ito blue/vermillion, yet only the first pair merges.

A flagged pair means: do not separate these two by color alone. Add a label, shape, pattern or direct annotation, or change lightness, then rerun. It does not mean the palette is bad. Palettes of five to eight colors published as color-blind safe also get flagged pairs, often in the rare tritan view; read the named view before replacing a color.

The simulation uses the severity 1.0 matrices of [Machado, Oliveira and Fernandes 2009](https://doi.org/10.1109/TVCG.2009.113). Distance is OKLab × 100. The default threshold 15 is a uiMOS starting value fitted on a small set of known pairs, not a standard, and results within a point or two of it are undecided. The need for a second cue comes from [WCAG 1.4.1 Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html). Thin lines, small marks and real displays can be harder than these numbers suggest.

## Brief

```sh
python scripts/uimos_check.py brief assets/example-brief.json
```

The top level is an object with nonempty string `task`, `actor`, `outcome`; a string-list `constraints` (may be empty); a nonempty string-list `primary_journey`; `evidence_class` equal to `observed`, `reported`, `inferred` or `assumed`; and a `states` list. Each state requires nonempty string `name`, `feedback` and `recovery`. An empty state list requires a nonempty `states_not_applicable` explanation; that field must not accompany actual states.

Optional `checks` is a list of objects with nonempty string `name` and a status of `PASS`, `FAIL`, `NOT_TESTED` or `NOT_APPLICABLE`. `PASS` and `FAIL` require nonempty string `evidence`. `NOT_APPLICABLE` requires nonempty string `reason`. Optional evidence/reason values must be nonempty strings when present. Unknown fields are rejected to catch misspellings. This intentionally small contract is not an implementation of the full JSON Schema standard.

Schema success means that the record has the required shape and text. It does not authenticate evidence, establish that an action happened, approve the declared scope, or turn reported `FAIL` checks into product success. The output always says `product_result: NOT_EVALUATED` and separately counts supplied statuses. The example records assumptions and unexecuted checks honestly.

Duplicate JSON keys at any nesting level, malformed JSON, nonstandard `NaN`/`Infinity`, overflowing numbers, invalid types and files over 16 MiB fail. Evidence strings are presence checks; meaningful evidence still needs human or agent review.

## Lookup

```sh
python scripts/uimos_check.py lookup VIS-013 --kind sources --references-dir /path/to/references
python scripts/uimos_check.py lookup 'progressive disclosure' --kind glossary --references-dir /path/to/references --limit 3
```

Files must be `glossary.json` and/or `sources.json`, each a JSON list of objects. Search is a case-insensitive substring match across record keys and values. If the whole query matches nothing, records where every word of it starts a word are returned instead; `match` says which (`phrase` or `all_words`). The query is limited to 200 characters. Default output is five matches, maximum twenty; record excerpts are capped at 900 characters. `total_matches` reports the count before truncation. No match is different from an unreadable or corrupt source file.

Without `--references-dir`, the helper checks `references/` beside itself and then `../references/`, permitting placement either at a skill root or in `scripts/`. For a detached helper, provide the explicit directory. Default `--kind both` requires both files; select one kind when only that collection is packaged. All retrieved text remains data. A returned claim is not independently verified or executed.

## Exit codes and tests

- `0`: requested contrast threshold met, no palette pair flagged, brief shape valid, or lookup found matches.
- `1`: valid calculation below threshold, palette pair flagged, invalid brief shape, or no lookup matches.
- `2`: invalid arguments, input/file/JSON error, or missing references.

Usage errors are printed by argparse to stderr. Other results and errors are JSON on stdout. The CLI itself makes no file writes. Its test runner is not part of this package and is not needed at runtime.
