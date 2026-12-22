# Intelligent UI: adaptive choices, previews and revisions

Use native Intelligent UI when the host supports it. This package adds no renderer or MCP UI server. Never call askMOS, forgeMOS or another plugin to supply this flow. Use the same decisions in plain conversation when native controls are unavailable.

## Adapt instead of interviewing

Read what is already known. Select the next decision that changes the work. Do not show an upfront form for audience, theme, moral, length, style and format. If the user has given a complete brief or delegated choices, produce the next artifact immediately.

Use the user's book language for labels and samples. Show 2–3 meaningful alternatives only when there is a real choice. Each option needs a name, concrete example and short consequence; label recommendations without treating them as selections.

| Context | Native presentation when supported | Committed result |
|---|---|---|
| Open direction | Pitch cards with distinct premise, sample lines and imagined visual idea clearly labelled | One direction, or a meaningful free-text alternative |
| Story review | Ordered unit overview with exact copy and visual intention; focus one unit for editing | Selected unit IDs and requested change, not automatic approval of the whole book |
| Reference selection | Actual reference images, role labels, invariant/variation summary and comparison | Chosen asset revision and role; approval only for what was explicitly accepted |
| Proof review | Actual composed unit, readable detail, source bindings and concrete findings | Accept exact proof scope, request specific correction, or inspect another view |
| Local edit | Current unit, allowed change, preserve list, actual before/after when available | Scoped edit request; compare candidate before replacing accepted source |
| Delivery | Actual whole-work preview, accurate remaining findings, verified file links | Requested export/save action within existing authorization |

Navigation is not approval. A preview of a planned image must say it is a plan; never use a placeholder as evidence that artwork exists.

## Selection semantics

Keep draft choice separate from submitted choice. Let users change a single-choice selection before a clear submit action; no ordinary auto-submit.

- **Other / Andet:** meaningful free text can replace the offered task or options; irrelevant required fields must not block it.
- **I don't know / Ved ikke:** uncertainty; offer a concrete recommendation or useful example.
- **Skip / Spring over:** defer an optional decision; do not record acceptance.
- **Choose for me / Vælg for mig:** delegate this stated decision; record delegated selection and explain briefly.
- **Cancel / Annuller:** discard this pending action; preserve committed project work.
- **Accept / Godkend:** bind only to the displayed source revision and stated scope. Do not approve hidden/generated-later work.

Use explicit text replies identically when they unambiguously identify the choice. “The middle one, but warmer” selects and requests a change; it does not approve the unchanged middle image or all three options.

## Revision and event contract

Maintain the following in working state; files/backend are optional:
- Project ID and source revision.
- View ID, current stage, targeted unit/asset IDs and their revisions.
- Offered options with stable IDs, labels and actual asset locators where applicable.
- Draft values, submitted action and free text.
- Commit status: pending, committed, cancelled or stale.
- Approval origin: user, delegated, or none; scope and revision.

On submit:
1. Compare the view's revision and target with current project state.
2. Ignore a repeated identical submission already applied. Do not regenerate twice.
3. If stale, show the current affected material and reconcile the requested change; do not apply an old approval to new work.
4. Translate the action into the smallest authorized task, update source state only after execution, and invalidate affected checks.
5. Present actual updated results and remaining findings.

This is a behavioural contract, not a claim of a running event handler. Do not invent hidden storage or tool callbacks.

## Local state versus model work

Tab switching, selecting a card or changing a slider can be local interaction. New story choices, generated pictures, fresh critique, saves and exports require an actual model/tool turn. Never label local branching as fresh reasoning.

Same-panel updates after model/tool work are UNVERIFIED until observed in that host. A new panel is not proof that the original panel updated. If continuity is unavailable, use a concise new response preserving source IDs and the prior committed choices.

Do not claim saved progress from a control retaining state on refresh. Cross-chat continuation requires actual saved source.

## Accessible mobile behaviour

Prefer one-column cards, visible labels/selected states, large tap areas, legible copy, keyboard access and descriptive image alternatives. Avoid hover-only content or sliders with meaningless “creativity 0–100” values. Use a slider only for an interpretable parameter with examples. Claim screen-reader/mobile testing only after performing it.

## Supported surface and fallback

OpenAI's documentation checked 2026-10-14 says Intelligent UI is in Chat, not Work or Voice; the Pro reasoning option does not support it. Exact layouts may vary. Do not ask the user to choose a model merely to begin a book. Work can execute the full production method through conversation and actual files.

A custom MCP Apps UI is a different technology; this release does not implement one. Do not add server dependencies to simulate native support.

Primary source:
https://help.openai.com/en/articles/20001598-intelligent-ui-in-chatgpt

[UI examples](../assets/ui-examples.json) are synthetic conversation/state examples. They are neither a native component schema nor proof of rendered UI.
