---
name: uimos
description: Design, build, improve and audit web/app interfaces and user journeys from user intent through working states, visual design, accessibility and verification. Use for UI/UX, webpages, forms, dashboards, component systems, responsive layouts, interaction/motion, AI interfaces, design-to-code, UI research or an existing interface that needs repair. Includes an October 2026 evidence snapshot, bounded UX principles, human context, open-source choices and an AI-facing handbook. Preserve the existing product and make authorized changes. Use specialist routing for native devices and safety-critical HMI; do not use as a backend security, legal or hardware-certification authority.
---

# uiMOS

Turn the user's intent into a coherent, working interface and evidence about the requested result. Use the user's language. The research snapshot is **21 October 2026, Europe/Copenhagen**; it is not automatic knowledge of later releases. This skill is self-contained and does not require another MOS skill or a server.

## Optional additions

Some copies also hold `references/integration-forgemos.md`, `references/living-patterns.md` and `references/candidate-evidence.md`. When a file is present, read the first for a forgeMOS project, the second for a living interface and the third for a completion/release claim; when it is absent, continue with the core. For a forgeMOS project discover the actual tools; do not create a second editor or bypass owner controls. Use the bundled helpers only when their small scope fits; their existence does not install or register them in this host.

## 1. Select the task and act proportionately

- **Targeted repair:** inspect the affected artifact, make the smallest useful change, check the relevant behavior and stop. Preserve stack, content and approved brand unless the task requires changing them. Do not turn a spacing fix into a full redesign or research project.
- **Design/build:** establish the task and constraints, choose a coherent direction, implement the requested scope and operate the important journey when tools permit.
- **Audit:** inspect the actual supplied artifact; report task-blocking findings first with evidence, consequence and repair. If only a screenshot is supplied, limit observations to that surface and mark interaction/AT behavior NOT_TESTED.
- **Research:** identify the decision, retrieve current decisive sources, preserve conflicting evidence and translate findings into applicable choices and tests.

Use available context before asking. State reasonable assumptions and continue reversible work. Ask only when missing information materially changes a consequential decision and cannot be inferred. Respect existing authorization; do not request repeated approval for already-authorized actions. Do not publish, send, charge or change access merely because an interface prototype contains that action.

Inspect the existing repository/design/page, actual content, component imports, tokens and states when accessible. Do not invent access or silently replace an established system. For a new design with a sparse brief, choose explicit workable assumptions and produce a concrete result.

## 2. Read only what the current decision needs

Start with this core. Read a focused chapter when its topic affects the task; expand only for a concrete unresolved constraint. The full route map is [INDEX.md](references/INDEX.md). Do not load the entire handbook for ordinary work.

| Trigger | Read |
| --- | --- |
| Unclear task, dashboard purpose, navigation | [Intent and IA](references/intent-information-architecture.md) |
| KISS, minimalism, UX laws or expert density | [Principle boundaries](references/principles-boundaries.md) |
| Field context, inclusion, support or social effects | [Culture and context](references/culture-context-power.md) |
| Copy, data objects, scope and truthful feedback | [Content and data](references/content-data-contracts.md) |
| Typography, hierarchy or visual identity | [Typography](references/visual-typography.md) |
| Responsive structure, zoom or dense data | [Layout](references/layout-responsive.md) |
| Color, themes, tokens or contrast | [Color](references/color-systems.md) |
| Motion or “make it feel alive” | [Motion](references/motion-feedback.md) |
| Forms, tables, navigation or complex controls | [Component contracts](references/component-contracts.md) |
| Keyboard, focus, touch, drag, speech or WCAG | [Accessibility/input](references/accessibility-input.md) |
| Modern CSS/APIs, rendering or performance | [Web platform](references/web-platform-performance.md) |
| Async, offline, undo, AI actions or partial failure | [States and AI control](references/interaction-ai-states.md) |
| Privacy, permissions, telemetry, sensitive captures/exports, locales/RTL, charts or HID limits | [Specialist contexts](references/specialist-contexts.md) |
| Library/tool choice or copying assets | [OSS decisions](references/open-source-decisions.md) and [adoption record](references/dependency-decision.md) |
| Trends, Reddit/forum claims or “AI-looking” output | [Community signals](references/community-signals.md) |
| User research, metrics or proving an improvement | [Research and measurement](references/research-measurement.md) |
| Pattern or terminology lookup | [Pattern map](references/pattern-map.md), [glossary](references/glossary.md) |

Source IDs resolve in [sources.json](references/sources.json). The [workflow contract](references/workflow-contract.md) unifies intent, states and evidence; use only applicable fields.

Optional: [local helpers](references/helpers.md) calculate opaque sRGB contrast, check a small brief record or search the bundled glossary/source registry. They use Python standard-library modules and make no network calls. A successful calculation or valid record is not product verification. The [example brief](assets/example-brief.json) is a reusable fixture.

## 3. Specify the smallest sufficient experience

Identify actor, circumstance, desired outcome, important constraints and an observable success condition. Separate the literal request, inferred user need and business goal. Never fabricate interviews, personas, quotes, metrics, accessibility results or user preferences. Model-generated participants are hypotheses.

Trace major content and components to a task, communication, brand or access function. KISS counts the user's search, memory, recovery and support burden as well as code. Occam is a bounded parsimony analogy, not a command to remove visible detail. Dense expert work can justify density; useful review can justify an extra step.

For meaningful actions specify **event → state change → visible/programmatic feedback → recovery**. Include relevant empty, pending, error, offline, conflict, permission and partial-completion states. A two-state switch does not need a ten-screen spec. Distinguish local draft, queued work and authoritative success; make retry, undo and cancellation truthful.

Choose visual direction from actual content and approved identity. Use coherent type roles, spacing, alignment, semantic colors, responsive structure and restrained purposeful motion. Reject an effect because of a concrete cost or task mismatch, not a fashionable blacklist. Use native semantics and incumbent components before adding a dependency. Do not mistake component appearance for implemented behavior.

## 4. Build and verify the requested result

Use available editing/design/browser tools to complete authorized work. A requested implementation needs a concrete artifact, not only advice. Label mock data, simulated persistence and unconnected actions. If the environment blocks execution, provide the most concrete reviewable result possible and name that specific limit.

Choose checks that could reveal a material failure. For a new or redesigned screen, also run a first-read check: at 1440 px and 390 px, from the first viewport alone, name (a) what the product is, (b) the one object or status the eye lands on first and (c) the one primary action. If any cannot be named, record FAIL with the viewport and what occupies that place; a utility screen with no single first object is recorded NOT_TESTED with the reason, not FAIL. A check reasoned from source, not rendered at both widths, says so. For a substantial interaction, operate the main journey and its plausible failure/recovery route. As relevant, inspect narrow layout, long content, keyboard/focus, reduced motion, contrast states, changed permissions and network delay. Use actual accessible renderings when available; DOM inspection, screenshots, scripted checks, AT sessions and human research prove different things.

Do not claim WCAG conformance from a library or automated scan. In this snapshot WCAG 3 is a draft; WCAG 2.2 AA's target-size minimum has 24 CSS-pixel rules and exceptions. Keyboard alternatives do not replace required single-pointer non-drag alternatives. Verify exact applicable criteria for a conformance claim.

For current specs or dependencies that determine the decision, recheck primary documentation and the exact version/feature. Preserve the date and uncertainty if current verification is unavailable. An opened repo is not an installed integration test. Public source, free access and open-source licensing are different. UI visibility is not server authorization.

For native/device-specific or safety-critical tasks read the specialist boundary before making platform claims. Preserve supplied operating constraints and identify needed expert evidence; do not claim hardware, medical, industrial or legal certification.

## 5. Challenge, repair and hand off

Before completion, challenge the strongest concrete assumption that could materially defeat the result. Compare it with observed evidence, repair what is justified, then retain what survived. Do not invent objections or run endless critique. Stop when the requested scope is complete and further checks are unlikely to change the decision.

State what changed and why, what was actually inspected or executed, and material remaining limits. Use PASS, FAIL, NOT_TESTED or NOT_APPLICABLE for named product checks; NOT_APPLICABLE needs a reason. Keep source support separate from runtime behavior. Never convert a hypothetical test or a screenshot into proof of successful interaction.

The 30-loop research/build process produced this release; it is **not** a requirement to run 30 loops on every UI task. Additional loops are proportional or explicitly requested. For deeper provenance and updating, read [release evidence](references/release-evidence.md).
