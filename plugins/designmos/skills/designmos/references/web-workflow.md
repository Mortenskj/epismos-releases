# Website and UI adaptation

Editorial adaptation of an idea in case 43 of *50 Claude Use Cases for Architects*
(June Chow and Tianyu Xu, June 2026): start from content, context and assets, then
build, test and prepare delivery. No web builder or hosting service is supplied by
designMOS.

## Start with the actual user task

Identify the visitor, main task, necessary content and success observation. Read
the real page/code/screenshot and accepted brand assets before diagnosing layout.
If the site is absent, a symptom such as “CTA is hard to find” supports a test
hypothesis, not a specific placement decision. Ask for the one missing source
needed to inspect it; continue with a conditional test plan if useful.

Carry accepted logo geometry, imagery and visual direction through the edit.
Make the smallest change that addresses the observed task failure. Architectural
adjacency can inspire information grouping, but web interactions require their
own browser, semantics, accessibility and user-task checks. Do not treat a visual
analogy as a web best-practice claim or an image mockup as a working interface.

## Build with the available surface

Use an actual fitting frontend/design skill or code tool when exposed; read it
first. Keep the current stack for an existing site. For a small standalone page,
prefer a self-contained deliverable with usable native controls and no unnecessary
dependency. Link, button, form, navigation and heading semantics must match what
the control actually does. Keep needed content available when optional script
enhancements fail. Never fabricate a preview URL, deployment or tool connection.

## Test what matters

Freeze a concrete task and an expected observable result before changing the UI.
For example: find the primary action, activate it by keyboard/touch, and reach
the correct destination without assistance. Compare before and after when an
improvement claim depends on that comparison. A small formative test can identify
problems; it is not a conversion-rate or population-level performance proof.

Check relevant viewport widths and real interaction: reflow, readable hierarchy,
keyboard focus, action targets, error/empty states, content access and unintended
brand change. Readability must survive zoom; shrinking text is not a universal
mobile solution. Check reduced-motion behaviour for introduced animation.
Record actual viewport/engine and distinguish an emulated viewport from a test
on a physical phone or the native ChatGPT UI. Automated checks cover a subset;
do not claim full accessibility conformance from screenshots or an automated scan.

Useful current primary references, opened 2026-10-09:

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) is the normative standard.
- [Reflow 1.4.10](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html):
  vertically scrolling content should work at 320 CSS px without two-dimensional
  scrolling, except content that requires two-dimensional layout.
- [Target size 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html):
  24 by 24 CSS px or an applicable stated exception; larger important controls
  can be a deliberate design choice. This is not a universal 44 px AA rule.
- [Focus not obscured 2.4.11](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html):
  author-created content must not entirely hide the component receiving focus.

The Understanding pages are informative explanations. Verify current exact
criteria when making a conformance claim. Regulatory applicability is separate.

Deliver the functioning artifact, the task it improves, actual test evidence and
remaining limits. Publish only within the user's authorised destination/scope.
