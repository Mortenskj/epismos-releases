# Visual hierarchy and typography

## Contents

- Task before styling
- Type roles and constraints
- Diagnostic recipes
- Applicability and falsifiers

## Task before styling

**uiMOS synthesis:** Declare the screen's job before choosing an aesthetic: orient, read, compare, decide, enter data, monitor, create or recover. Name the primary object, the most consequential action and what must remain visible while acting. Then assign visual emphasis. A product page and a campaign landing page can share a brand without sharing density or heading scale.

Carbon explicitly distinguishes productive tasks from editorial or expressive moments; its guidance permits blending when the task changes. Its separate type sets use different sizes and heading behavior. This supports context-dependent hierarchy, not a rule that every dashboard needs small text or every website needs giant headlines. [VIS-001, VIS-002]

For an initial design, use one strong hierarchy decision rather than increasing weight, size, color, motion and borders simultaneously. Example: on a case-management queue, the next deadline and case state may deserve emphasis; on a portfolio, the work itself may. Record the decision and ask whether a user can identify the next useful action from content and grouping alone.

## Type roles and constraints

Create named roles for display, page title, section title, body, control label, supporting text and numeric data. Match semantics to document structure; CSS size is independent of heading level. Prefer a compact set of repeatable roles over arbitrary values on each element. Preserve the project's established typeface if it works, then inspect x-height, ambiguous glyphs, weight availability, language coverage, numeral style and rendering.

GOV.UK's current type scale uses relative CSS units and larger small-screen body text than its earlier system. Its body token is 19px in the documented small and large layouts. This is a useful counterexample to automatically shrinking every mobile text style, not a requirement to adopt 19px everywhere. [VIS-004]

**Starting heuristics, not standards:** for ordinary prose, start near 16–20 CSS px at the default zoom, then test the actual font and audience; use a readable line length, often around 45–75 characters, and a body line height around 1.4–1.7 as a starting range. Dense professional tables can need a different compromise. Do not claim WCAG mandates a universal 16px minimum. Adjust to real language, viewing conditions, text enlargement and task performance. Use `rem`-based bounds in fluid type; avoid a viewport-only value that defeats zoom.

Separate alignment decisions: align prose with the reading direction, use tabular numerals where comparisons benefit, and align numeric columns consistently. Do not use a monospaced face as a shortcut for making every interface look technical. Avoid all-caps paragraphs, long centered body copy, and tiny low-contrast secondary information when it carries decisions.

Font licensing is independent of code licensing. GOV.UK directs services outside its stated brand context to alternatives to GDS Transport. Inspect the font's actual permissions before redistributing it. [VIS-005]

## Diagnostic recipes

1. Replace placeholder headlines with realistic long content, an empty value, large numbers and translated labels. Check whether hierarchy still describes the information rather than a perfect mockup.
2. Read only headings and control labels. Can the task and choices be reconstructed without the decorative layout?
3. Inspect default size, browser zoom, narrow width and system font fallback. Check truncation, clipped diacritics, line-height collisions and lost controls. Record what was actually rendered.
4. Review weak hierarchy at the level of the page first: primary action, section grouping, relative spacing and type role. Repeatedly polishing icon strokes cannot fix an unclear task.
5. If using a display face, compare its emotional fit and reading cost against the existing typeface with representative content. Do not infer usability from designer preference.

## Applicability and falsifiers

Use restrained typography for repetitive focused tasks and stronger editorial expression when reading, storytelling or brand distinction warrants it. This is a decision heuristic. A falsifier would be representative users failing to find or read important content in the chosen treatment, or expert users losing needed comparisons because the typography consumes too much space. Measure that task before treating whitespace or density as moral qualities.

Do not apply a blanket 'anti-AI style' blacklist. Generic output often comes from weak content, unearned visual emphasis and repeated composition, but a familiar layout can be appropriate. Preserve a coherent visual direction and improve the task model, specificity and finish.
