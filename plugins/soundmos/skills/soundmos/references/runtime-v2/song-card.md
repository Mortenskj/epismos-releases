# Minimal populated song card

For a complete Suno handoff in supported Chat, compose one compact native
Intelligent UI form in this answer. The user need not ask for the card or assemble
fields from prose. A narrow request shows only its field; text-only requests win.
Use the actual host response format, not invented syntax or a separate-tool gate.

## One useful view

Use a single readable column: Song name; multiline LYRICS; multiline STYLE;
EXCLUDE (empty if unnecessary); collapsed Advanced. Keep the full text editable
without printing a second complete song above the form. Prefer ordinary controls
and buttons; no custom graphics, animation, tabs or dashboard needed for this job.
Use comfortable bounded text areas and expandable detail rather than a wall of
explanation. Readability and complete exact text outrank decoration.

Associate each visible label with its control. Accessible names are Song name,
LYRICS, STYLE and EXCLUDE; adjacent text alone is insufficient. Expose validation
errors as text linked to the affected field, not just color or an icon. Keyboard
and touch must reach the same actions; do not rely on hover or dragging.

Copy title/LYRICS/STYLE/EXCLUDE separately, with only the current exact field text.
Show live code-point AND UTF-16 counts for budgeted fields. Derive one aggregate
status from current values and the Suno contract; invalid edits disable validated
copy/Apply and retain every draft character. No separate static 'ready' badge.
A copy click is not proof of clipboard success; retain exact selectable text.
Advanced contains only verified current platform controls. Unknown settings remain
unchanged; say so briefly rather than inventing slider names or preferred values.

## Draft → submitted change → working revision

Keep one internal song identity, language and accepted revision across fields.
Local edits are drafts. One Apply edits action must return changed values to the
conversation, including its base revision and song/language identity when the host
can submit them. These values are continuity metadata, not authentication.
Only actual returned values or a user message commit a change. Acknowledge the
actual delta briefly, preserve unaffected fields and update the current card.
Selection, applying edits, external saving and Suno generation remain separate.

Compare a submission's known base revision with the latest accepted working version
in accessible conversation. Reject a known older base without overwriting it;
show the conflict and preserve both texts. An explicit request to restore an older
version can authorize that separate change. If metadata is missing, compare the
submitted fields with current work and resolve material ambiguity rather than
silently replacing everything. Never claim authoritative cross-card enforcement.

## Capability and failure boundary

Absence of a separate UI tool is not a failed native attempt. Do not output a
specification and claim it is a rendered form. If rendering fails and the assistant
can observe/respond, return exact separately copyable fields without another
onboarding. Respect explicit native-only requirements. A host failure that hides
the whole response cannot be repaired retroactively inside that same response;
do not promise automatic recovery from an unobserved host error.

A fixed custom editor needs a real MCP Apps resource and tested bridge. This
skills-only contract deploys none. See [native boundaries](native-ui.md).
No automatic external save, multi-field Suno paste, submission or audio generation.

## Optional exact local snapshot

`scripts/delivery_snapshot.py` uses compose_guard to preserve exact fields, merge
omitted fields, keep declared protected occurrences and emit one validation status.
It provides no storage, authentication, semantic critic or host-wide gate. The
caller must supply the actual previous state; hand-edited snapshots are not trusted
canonical authority. Unknown current state cannot be repaired by inventing one.

CLI input: `{data, previous?, expected_revision?}`. `data` requires song_id, title,
language, fields {style?, lyrics?, exclude?}; optional settings/protected_spans,
instrumental and stricter budget/lyrics_budget. Initial revision is1. A revision
requires a positive integer previous.revision and matching integer expected_revision,
plus the same song_id and exact language identity. A different-language master starts
a separate snapshot chain; never relabel inherited lyrics by changing only metadata.
Known settings, instrumental flag and stricter budgets persist
when omitted. Counts bind exact strings; no whitespace/Unicode normalization.

If an edit drops a protected occurrence, keep its returned text as a draft.
For the next change, supply the checked base that still contains the approved
refrain count and apply the intended edits against it. A failed draft alone
cannot establish how many repetitions the owner selected.
