# Layout, density and responsive behavior

## Contents

- Content relationships
- Density and responsive transformations
- Verification recipes
- Domain-dependent composition

## Content relationships

Treat layout as a representation of relationships: parent and child, label and value, state and action, summary and detail, comparison and sequence. Use proximity, alignment, whitespace and restrained boundaries to express those relationships. This is uiMOS design synthesis, to be checked on real tasks. A uniform card grid is not a neutral choice: it implies parallel peers. Use it only when the information fits that model.

Build from the smallest meaningful content arrangement, then widen until the relationships justify extra columns. GOV.UK recommends a single-column start, bounded text lines and flexibility when content needs wider pages. web.dev also describes adapting layouts to the content. Their guidance supports content-led breakpoints; it does not prescribe one breakpoint set for every product. [VIS-003, VIS-011]

For implementation, prefer natural document flow, intrinsic sizing and grid/flex layouts to coordinate-based reconstruction. Use `minmax(0, 1fr)` and explicit overflow handling where needed; a long token must not silently determine the entire grid's width. Treat these as implementation techniques to validate in the target stack. Avoid CSS visual ordering that produces a different reading or keyboard sequence unless the resulting semantics are explicitly verified.

## Density and responsive transformations

Density is a trade-off between simultaneous information, target comfort and scanning effort. A high-frequency professional comparison task may benefit from compact rows and persistent filters. A first-time form can benefit from fewer decisions visible at once. Offer density controls only if the workflow merits the added state and maintenance.

Do not shrink a desktop composition proportionally. Decide, for each region, whether to wrap, stack, simplify, progressively disclose, move or allow a local scroll. Preserve the same task, labels and state. A chart may need an explanatory summary; a table may need pinned identifiers or column selection. Hiding the only route to an action is a functional regression.

W3C's Reflow explanation distinguishes ordinary content from sections requiring two-dimensional layout. Tables and maps can qualify for a scoped exception; this does not exempt surrounding prose or automatically exempt every table cell. The common horizontal-language test width is 320 CSS px, corresponding to a 1280 CSS px viewport at 400% zoom. [VIS-008]

## Verification recipes

- Test narrow, intermediate and wide widths using actual content. Include an in-between width, not just device presets. Inspect whether primary content and controls overlap, clip or disappear.
- Test text enlargement to 200% and the required reflow conditions separately. They address related but different requirements. Do not label a screenshot at one narrow width a full accessibility audit. [VIS-010]
- Apply the text-spacing override test: line height 1.5, paragraph spacing 2em, letter spacing .12em and word spacing .16em, where the writing system supports these properties. Verify no content or function loss; these are tolerance values, not mandatory visual defaults. [VIS-009]
- Test long translations, RTL reading order, mixed-direction numbers, unbroken identifiers, empty datasets, thousands separators, large totals and user-generated content.
- Inspect fixed headers, sticky actions, open keyboards and safe areas. Keep focused fields and error context visible. Check that overlays do not hide required controls at zoom.
- Check print/export views when the task includes records, receipts or reports; remove nonfunctional chrome while keeping headings, provenance and essential meaning.

`text-wrap: balance` can help short headings; `pretty` and `stable` have different purposes. Treat text wrapping as enhancement with per-value support checks, rather than inserting manual line breaks that fail at different widths. [VIS-012]

## Domain-dependent composition

| Context | Start from | Likely failure of a generic template |
| --- | --- | --- |
| Marketing / editorial | narrative hierarchy, credible proof, useful next action | large decorative hero postpones the actual proposition |
| Dashboard / operations | decisions, exception states, comparison and recency | equal-sized metric cards obscure what needs action |
| Public service / consequential form | eligibility, comprehension, save/recovery, review | novelty and compressed labels increase ambiguity |
| Creative tool | canvas/object, tools, history, selection and feedback | excessive whitespace hides controls and destroys working area |
| Commerce | discovery, comparison, total cost, availability and checkout | visual polish hides uncertainty or imposes unwanted choices |

These are starting models, not measured prescriptions. The strongest falsifier is failure on a representative task: increased search, lost comparisons, navigation loops or inability to recover. Keep the structure that survives that test, even when it is less fashionable.
