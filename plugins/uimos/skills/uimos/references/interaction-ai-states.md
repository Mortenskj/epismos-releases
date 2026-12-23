# Stateful interfaces, resilient journeys and AI control

**Load when:** designing asynchronous actions, editing, notifications, network failure, offline work or AI-assisted/agentic features.  
**Evidence cutoff:** 2026-10-21. Source IDs resolve in `sources.json`.  
**Status:** the state models and test cases below are proposed uiMOS design policies; they have not been evaluated on a deployed product.

## Contents

1. Design transitions, not only screens
2. Honest asynchronous feedback
3. Recovery, retry and offline operation
4. Human-AI interaction
5. Testable pattern cards
6. Required handoff

## 1. Design transitions, not only screens

A polished default screen is an incomplete specification. For each principal object and action, enumerate the states that alter what the user can do. Separate data state, request state, permission state and presentation state. A selected row can simultaneously contain stale data and have an update pending.

Use only states the task needs, but consider:

| State | User question to answer | Design obligation |
| --- | --- | --- |
| First use | What can I do here? | Explain the useful starting action |
| Empty | Is there really nothing? | Distinguish no data from no matches |
| Loading | Has my action started? | Acknowledge work without claiming completion |
| Partial | What is already usable? | Preserve independent completed work |
| Success | What changed? | Show the result where the task happened |
| Error | What failed, and what survives? | Provide correction or a safe next step |
| Offline | Is my work saved or queued? | State the actual persistence boundary |
| Conflict | Which version will win? | Preserve alternatives or explain resolution |
| Permission denied | Am I allowed to proceed? | Provide an appropriate route or explanation |
| Cancelled | Did anything already happen? | Distinguish local stopping from confirmed reversal |

This table is an implementation checklist, not a universal requirement to display ten separate screens. Apply it to a user journey and remove inapplicable states with a reason.

**Failure condition:** if the design cannot explain what happens after a delayed, duplicated or rejected action, its visual specification is ahead of its interaction design. Resolve the state contract before adding elaborate animation.

## 2. Honest asynchronous feedback

Acknowledge activation quickly. For long tasks, distinguish preparation, processing and completion when those phases are genuinely observable. Do not display fabricated percentages or claim success merely because an animation reached its end.

Use skeletons when they predict useful content structure; use a simpler status indicator when the structure is unknown. Preserve stable dimensions and readable existing content during refreshes. Avoid making a returning user re-read introductory loading copy after every small action.

Expose meaningful status changes programmatically without repeatedly moving focus. WCAG 4.1.3 concerns status messages that assistive technology can announce without receiving focus; the goal includes avoiding unnecessary interruption. Choose the announcement scope and urgency carefully. [WEB-025]

**uiMOS proposal:** keep transient feedback near the changed object, and use a persistent result or activity record when completion must be reviewed later. A toast is supplementary for durable consequences. If a user misses a fleeting message, they should still be able to determine what happened.

Treat disabled actions deliberately. Either make the reason clear, or let the attempted action explain the unmet requirement without losing work. Do not use unexplained disabled controls as the only way to teach a complex prerequisite.

## 3. Recovery, retry and offline operation

Classify actions by consequence and reversibility. An optimistic visual update can be appropriate for a low-risk preference if failure can be reconciled transparently. For a consequential transaction, show pending status until an authoritative result is available.

HTTP defines idempotence in terms of the intended effect of repeating an identical request. RFC 9110 warns against automatically retrying non-idempotent requests unless their semantics or original outcome make it safe. The existence of a retry button does not establish that the backend is safe to repeat. [WEB-035]

**uiMOS implementation contract:** for every retryable mutation, document how duplicate requests are recognized, how the final result is read back, and what the interface does after an ambiguous timeout. A client-side timeout may leave the completion state unknown. Prefer checking the operation's status to inviting repeated submissions blindly.

Offline work requires explicit persistence and reconciliation decisions. Browser background tasks are bounded: service workers can be stopped, retries are limited and some APIs need permissions. Background sync is not a promise of permanent execution or guaranteed eventual delivery. [WEB-029]

Choose among read-only cached access, local drafts, queued changes or no offline operation according to the task. Label stale information with useful context. For conflicting edits, preserve the person's contribution rather than quietly replacing it. If local storage is unavailable or cleared, report that boundary honestly.

Avoid pretending that “Undo” is universally possible. A deleted draft may be restorable; a sent message or completed external transaction may require a compensating action with different consequences. State what undo actually reverses.

## 4. Human-AI interaction

The Amershi et al. CHI 2019 work proposes eighteen guidelines addressing expectations, context, dismissal, correction and user control. Its evaluation included forty-nine design practitioners and twenty AI-infused products. It supports the relevance of these design concerns; it does not demonstrate the safety or effectiveness of every contemporary agent interface. [WEB-027]

The following are **uiMOS proposals derived for current implementation**, not a claim that the 2019 paper tested these exact mechanisms:

- Separate a suggestion, a prepared action and a completed action in the visible state model.
- Display the scope of an action before a consequential commitment: target, change, relevant data and reversibility.
- Allow a user to edit a proposal without restarting the whole task.
- Provide an ordinary manual route when AI uncertainty blocks progress.
- Make cancellation honest about actions already completed.
- Use confidence language only when its meaning is defensible; a precise-looking percentage without calibration can mislead.
- Show sources or evidence at the point where the user must assess the claim, rather than hiding them behind an ornamental badge.
- Preserve the user's expressed objective across regeneration; a new draft is not permission to change the task.

A conversation is useful for expressing ambiguous goals, exploring alternatives and explaining decisions. Conventional controls are useful for repeated, exact or readily enumerable operations. Prefer a hybrid when both are needed: language can define an intent, while structured fields and direct manipulation make the resulting plan inspectable.

Do not anthropomorphize uncertainty away. A human-sounding apology does not replace an actionable recovery path, and a reassuring avatar does not establish competence. Evaluate trust by whether the interface helps people rely appropriately on the system.

## 5. Testable pattern cards

### Card A — Asynchronous form submission

**Proposed contract:** preserve entered values; indicate pending state; suppress accidental duplicate activation without hiding progress; render field errors on rejection; show a durable receipt on confirmed success.

**Kill test:** introduce a timeout after the server accepts the request but before the client receives the response. If the interface invites a duplicate irreversible action, the retry contract fails. Actual execution requires a controllable backend fixture; this pack has not run that test.

### Card B — AI batch edit

**Proposed contract:** show a reviewable diff, affected objects and exclusions; allow changes to individual items; commit only the approved scope; report partial completion separately from full completion.

**Kill test:** change one object's version between preview and commit. The interface must surface the conflict or apply a deliberately defined reconciliation policy. “All done” is invalid when only some changes succeeded.

### Card C — Streaming result

**Proposed contract:** distinguish streaming from finished content; keep the user's reading position stable; allow stop; make copies/exports clear about partial status where that matters.

**Kill test:** stop halfway through a structured answer, navigate elsewhere, then return. Verify that the interface does not label the truncated result complete or silently lose the user's edits.

### Card D — Saved view or dashboard

**Proposed contract:** define filters, sorting, selection and timezone explicitly; make active constraints visible; distinguish no matches from missing data.

**Kill test:** load the same saved view after permissions or underlying data change. Verify that a stale cached result cannot masquerade as an up-to-date complete result. Do not claim the test passed without running it.

## 6. Required handoff

Deliver the journey, applicable states, action consequences, recovery behavior and verification evidence with the design. Record what was actually observed, what is inferred and what remains untested. For an AI feature, include where the person can inspect, correct, stop and resume.

A complete interface is not the one with the most states listed. It is the smallest coherent design that supports the intended task and its material failure paths. Use the state model to find missing behavior, then return attention to the user's actual work.

