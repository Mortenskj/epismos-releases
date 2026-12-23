# Accessibility, input and interaction contracts

**Load when:** designing or auditing controls, navigation, forms, overlays, motion, touch interaction, authentication or responsive behavior.  
**Evidence cutoff:** 2026-10-21. Source IDs resolve in `sources.json`.  
**Status:** standards and documentation have been read; no target product, browser matrix or assistive-technology combination has been tested in this research subtask.

## Contents

1. The accessibility contract
2. Semantics and input parity
3. Keyboard, focus and overlays
4. Pointer, touch, drag and speech
5. Reflow, perception and motion
6. Authentication and validation
7. Verification protocol and decision cards

## 1. The accessibility contract

Treat accessibility as part of task completion, including errors and recovery. Set an explicit target such as WCAG 2.2 AA, a supported browser/assistive-technology matrix and critical journeys. These are separate commitments. WCAG 2.2 is a W3C Recommendation; its normative criteria describe conformance, while the Understanding documents explain intent and techniques. Passing selected tests is narrower than claiming conformance. The retrieved WCAG 2.2 Recommendation is dated 12 December 2024. [WEB-001]

WCAG 3.0 is a **Working Draft dated 10 September 2026** in the retrieved primary source. Track it as a developing research input. Do not relabel a product “WCAG 3 compliant” or silently replace a contractual WCAG 2.x target. W3C states the draft can change and is inappropriate to cite as a finished standard. [WEB-002]

**uiMOS implementation rule:** record each criterion's applicability and evidence independently. Use PASS, FAIL, NOT_TESTED or NOT_APPLICABLE with a reason. Avoid a single invented “accessibility percentage.” A blocked checkout control cannot be averaged away by good image alternatives elsewhere. This is a proposed release policy, not a new W3C conformance model.

## 2. Semantics and input parity

Choose the element by the action: a link navigates; a button performs an action; a checkbox expresses an independent boolean choice; a radio group selects one alternative. Preserve native form semantics and labels. Add ARIA only when the native structure lacks required semantics.

ARIA does not implement keyboard behavior. A role changes what assistive technology is told, so a custom element must actually fulfill that role's behavior. APG examples also require browser/assistive-technology interoperability testing before production use. [WEB-003]

Represent every control as a contract:

- **Intent:** what changes when activated?
- **Name and role:** what a person sees and what the accessibility tree exposes.
- **Input:** pointer, keyboard, touch and any relevant alternative mechanism.
- **State:** selected, expanded, pressed, invalid, pending or unavailable.
- **Outcome:** visible and programmatic feedback.
- **Recovery:** dismiss, undo, retry or alternate route.

This contract is useful during AI implementation because it exposes missing behavior before styling can conceal it. A decorative button-shaped object with no action is a failed control; a functioning link with unusual styling may still be a poor affordance. Audit those separately.

Do not treat “mobile” as an input mode. A phone can use an external keyboard, voice control or a screen reader; a desktop can use touch. State the capabilities the design relies on rather than inferring a person from a screen width.

## 3. Keyboard, focus and overlays

Keep focus order coherent with task order. Prefer DOM order over positive `tabindex` patches. Ensure interactive elements are reachable, operable and visibly focused; a click handler on a generic element does not establish keyboard operability. [WEB-034]

**Verification recipe:** complete the principal journey without a pointer. Include opening and closing navigation, changing filters, correcting validation errors and returning after an overlay. Record which browser, operating system and input method were used. Repeat important routes with assistive technology; a keyboard-only result does not prove that controls are named correctly.

For a modal dialog, move focus inside, keep its tab sequence contained, support an appropriate dismissal path and restore focus sensibly. Initial focus is contextual: substantial structured content may warrant focusing the title; an irreversible action can favor the least destructive option. APG describes these distinctions. [WEB-004]

Use native `<dialog>` where it fits. Opening with `showModal()` differs from displaying the element non-modally. Implementing modal appearance with a dark backdrop alone does not supply modal interaction. Newer dialog methods and attributes require their own support checks. [WEB-012]

Choose a modal only when the underlying task must be interrupted. For supplementary information, a non-modal disclosure, side panel or popover can preserve context. This is a design decision to validate against the workflow, not an absolute ban on dialogs.

Sticky headers, footers and cookie layers create a specific failure risk: the next focused control can be hidden behind them. WCAG 2.4.11 AA requires the component not be entirely obscured by author-created content; complete visibility is the stronger design objective. Test focus at both viewport edges and while zoomed. [WEB-007]

## 4. Pointer, touch, drag and speech

For ordinary actions, favor activation semantics that support cancellation rather than triggering irreversible changes on initial contact. For custom drawing, dragging or spatial input, define what happens when contact ends, leaves the region or is cancelled.

Pointer Events unify mouse, pen and touch input. Pointer capture, `pointercancel` and `touch-action` influence gesture behavior; native scrolling or zoom can interact with custom handling. Keep event work bounded and test cancellation explicitly. These mechanisms do not supply keyboard operation. [WEB-020]

At WCAG 2.2 AA, target size minimum is **24 × 24 CSS pixels**, with spacing, equivalent-control, inline, user-agent and essential-presentation exceptions. This is a minimum conformance rule, not a universal optimal button size. Choose larger usable targets where precision, tremor, gloves or movement make the minimum unsuitable. [WEB-005]

Dragging needs a **single-pointer alternative that does not require dragging**, unless a stated exception applies. Adding keyboard arrows alone does not satisfy that requirement. A reorder interface could offer move-before/move-after controls; a slider can offer a numeric input or track activation. Verify the alternative performs the same meaningful operation. [WEB-006]

For speech interaction, the accessible name must contain the visible label text. Avoid showing “Save” while exposing an unrelated `aria-label` such as “Commit document mutation.” Distinct repeated controls may need contextual naming, but retain the words a person can see and say. [WEB-016]

**Failure condition:** if a visually obvious action disappears under keyboard, speech or non-drag pointer use, the design has capability-dependent functionality. Fix the action model rather than adding instructions telling users to switch devices.

## 5. Reflow, perception and motion

Test reflow with real content, long names and translated labels. WCAG 1.4.10 specifies a 320 CSS-pixel equivalent width for vertically scrolling content, with exceptions for content whose meaning requires two-dimensional layout. A dense table can have an appropriate local scrolling region; that does not justify making the entire page horizontally scroll. [WEB-017]

Separate aesthetic preference from perceptual requirements. WCAG's text contrast criteria include a 4.5:1 minimum for ordinary text and 3:1 for qualifying large text, with specified exceptions. Check the actual foreground/background pair and states; a palette swatch alone does not verify text over a translucent or photographic surface. [WEB-001]

**uiMOS design policy:** maintain meaning without color alone; reserve sufficient visual hierarchy for errors and the current selection; preserve reading order when grids collapse. When a background is visually active, reduce its activity behind text or place content on a sufficiently controlled surface. “Premium,” “glass” and “minimal” are not exemptions from readable content.

Honor `prefers-reduced-motion` by removing, reducing or replacing non-essential motion. Large scaling and panning can trigger discomfort. A reduced-motion treatment must still reveal state changes clearly; deleting the only progress or selection cue is a different failure. [WEB-019]

Classify motion by function before implementing it: orientation, feedback, spatial relationship or decoration. Prefer a short explicit transition to a perpetual loop when the purpose is to acknowledge an action. Preserve direct control of scrolling. Measure whether motion helps the specific task; no animation library can establish that by itself.

## 6. Authentication and validation

Authentication can impose memory and transcription burdens. WCAG 3.3.8 permits specified alternatives and assistance; support for password managers and paste can reduce these barriers. Do not disable paste or autocomplete simply to make the interface appear secure. Security and account-recovery behavior still require their own implementation review. [WEB-018]

Make errors actionable: identify the failed field or operation, state what needs changing and preserve valid work. GOV.UK's error-summary pattern links to erroneous fields and matches the wording of inline messages; it deliberately moves focus to the summary after submission. Use this as a tested service-design pattern, not a mandate to redirect focus after every keystroke. [WEB-026]

GOV.UK recommends validating when the user continues or submits, rather than while moving away from unfinished fields. This addresses its service-form context. For an editor, formatter or availability check, earlier feedback may be useful, but avoid announcing failure while the user is still composing a valid value. Explain why a different timing is chosen. [WEB-028]

## 7. Verification protocol and decision cards

WAI's preliminary checks explicitly do not constitute a complete accessibility evaluation. Use quick checks to discover obvious failures, then assess the relevant journeys and criteria more deeply. Do not present a green automated scan as an exhaustive result. [WEB-033]

**Proposed release sequence:**

1. Inspect native structure, labels, headings and landmark order.
2. Exercise the critical journey with keyboard and pointer.
3. Check zoom/reflow, long content, reduced motion and contrast states.
4. Test the agreed screen-reader/browser combinations.
5. Exercise error, timeout, permission-denied and interrupted states.
6. Record remaining untested combinations and any task-blocking failures.

**Card A — “Make this minimal.”** Preserve labels, focus visibility, recovery and meaningful state. Remove duplicate explanation and decorative containers before removing information needed to act. Test whether a first-time user can identify the next action without hovering.

**Card B — “Make this feel alive.”** Add responsive feedback and coherent state transitions first. Then add restrained motion where it communicates a relationship. Test reduced motion, interruption and rapid repeated use. A moving background is optional; reliable feedback is functional.

**Card C — “Make this control custom.”** Require a concrete benefit over the native control. Specify the complete interaction contract, implementation burden and test matrix. If customization creates a major accessibility burden for a minor visual gain, retain the native behavior and style its surrounding presentation.

**Scope boundary:** these are AI implementation and review instructions. No manual accessibility session, disabled-user study or complete target-site evaluation has been executed as part of this research pack.

