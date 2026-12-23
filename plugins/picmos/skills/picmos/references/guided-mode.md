# Guided Mode · picMOS 0.3 (MCP-fri, opt-in)

## Gating
Use **only** when the user explicitly requests interactive image choices, multiple
choice, a guided brief, style previews/cards, or “picMOS Guided Mode”. A clear
"lav billedet nu", "ret kun X" or "vurdér dette" task bypasses the form.
When the user requests the *first step* of guidance, **do not generate media**.
Use actual host-native controls where supported; no MCP server, own HTML renderer,
ChatKit, external images service or image API is required or added.

This is a proposed interface protocol, not a native UI implementation. A bundled
schema/script does **not** mount controls. The host actually rendering them,
accepting edits, returning values and enabling image generation are separate gates.

## Choose modules, not a 19-field wall
Data source: `../assets/guided/modules.json`. Use one native **phase** selector
when the user has not chosen create/edit/review/prompt_only/deliver. Phase changes
should locally show only the fields relevant to the chosen task; no new chat turn.
If the user has already stated the task, infer it and skip the phase question.

| Phase | Relevant modules | What not to ask |
| --- | --- | --- |
| CREATE | Objective, Art Direction, Creative Lab, Delivery | Edit mask, lock form |
| EDIT | Target change, Precision Edit, Delivery | Unrelated mood palette, new concept |
| REVIEW | Review goal; relevant output details | New art direction unless asked |
| PROMPT_ONLY | Objective, selected art choices, delivery | Image generation confirmation |
| DELIVER | Output requirements / actual file | Generative restyling |

The schema's `activate_only_if:preset_requested` is real: reveal preset number
1–50 only when the user asks for the catalogue, references a numbered recipe,
or opens preset selection. Use `scripts/recipes.py --id N` to read the chosen card (or the
`select_recipe(N)` helper function in `scripts/guided.py`) only with a real
selected ID and available files. Do not flood the form with 50 cards or imply
50 native images were generated. The recipe may suggest an approach but has
empty defaults; it never overrules user copy, labels or approved image geometry.

## Native controls, no simulated clicks
Use the host's genuinely exposed native controls with **bound state**:
- `radio-group` or `segmented-control` for a single phase/style/format choice;
  `checkbox` only for truly simultaneous choices;
- short `input` or `textarea` for subject, requested edit, exact copy and free notes;
- `slider` for optional intensity (1–100, step 1, named, number visible);
- a single clear **final submit** with a name matching the action.

In host-native response formats that support them, a self-contained form may
hold local selections through state and onChange, and call the host's advertised
final submission action once. Do not include runnable raw HTML/JS as a fallback.
Do not invent APIs, use unexposed component props, or promise that a skill can
force Intelligent UI. If the form is unavailable, report what was not rendered;
only offer an alternative if the user permits it, do not silently substitute
A/B/C prose or a new questionnaire.

## One surface: local navigation; one final submission
Use one concise heading tied to the current goal. Show normally 2–4 sensible
choices and no more than four unanswered fields per locally navigable group.
Implement local **Næste**, **Tilbage**, **Ret** and **Annuller** when possible,
without generating a new chat turn. Dynamic conditions like “Andet” expose a
free-text field **inside that same form**. Keep previous actual selections
while switching module. Review answers before the final send when several
modules were used; do not add a redundant approval ritual.

Clicking a style option or changing a slider must **not** submit/generate. A
provisional slider midpoint is not an answered preference until moved or
explicitly confirmed. No field has a default selected preference. Respect
`answered`, `unknown`, `delegated`, `omitted`, `unanswered`, `cancelled` in
[choice contract](choice-contract.md). Any *unknown* is not “choose for me”.

Visually distinct image choice cards can be used when the actual renderer/assets
support them. A preview is a **style illustration**, never a generated final
image. Use a short visible choice label, a genuine selectable hit area, a
non-color selected cue, keyboard focus and a separate preview/lightbox action
where necessary. Never claim a gallery/lightbox click means a selected style.
Text/radio controls are preferable when visual examples add no real distinction.

## One explicit action, not a live model in every local click
Final submit must include actual confirmed answers and revision; user-selected
phase on a general entry needs an explicit action/CTA. Map intent:
`create => generate_native`, `edit => edit_native`, `review => review_only`,
`prompt_only => deliver_prompt`, `deliver => deliver_only`. A form submission
is authorization only for that selected action, never for publishing, saving to
Drive, sharing with a site, changing another file or calling external models.
Use the host's actual native image tool after a valid authorized submit, if
available. A prompt-only or review workflow does not generate an image.

**FULL_MODEL_ADAPTIVE single-surface is UNVERIFIED.** Client-local branches
are not new model judgment; a new ChatGPT message that creates a second form
is not the same mounted panel. Do not rebuild the same panel on each turn and
label it a success. A final submit may create the *next model turn* and produce
the requested image without implying live same-panel adaptation.

## Accessibility, states, recovery
Controls should have stable accessible names and labels. One column on narrow
mobile screens, no horizontal scrolling, no hover requirement, visible focus,
keyboard-operable choices and error states. Do not use color as sole selected
cue. Tooltips are supplementary, not the only explanation. Sliders require
spoken/visible numeric value and clear anchors. Test actual keyboard/screen
reader/mobile behavior separately; writing this contract is not a WCAG pass.

If the user changes the entire goal in the free-text field, the current brief
must be reinterpreted after submit; do not force it into the earlier mode.
Latest explicitly submitted user decision wins only on the named field;
compatible earlier answers remain. A locked image/master is never silently
replaced by a failed edit, and a missing source prompts for a real source.
Cancel stops with no image call. Stale/unknown revision or unsupported value
is rejected without defaulting. Preserve confirmed values on validation error;
do not retry unknown external execution blindly.

## Scope and observed limits
Source technique: askMOS Native Pilot's local-first input/interaction contract,
PicMOS brief v1 and 50 preset catalogue (source read 2026-10-11). No technical
runtime dependency on askMOS, no copied proprietary renderer. OpenAI's current
Intelligent UI documentation confirms forms/buttons may be composed in Chat,
not guaranteed by a skill, and state need not persist across chats.
See [choice contract](choice-contract.md) and [native acceptance cases](guided-acceptance.md).
