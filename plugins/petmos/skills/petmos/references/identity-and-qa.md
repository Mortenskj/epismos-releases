# Identity, representation and acceptance

## Four policies, two kinds of lock

`FROZEN`: original approved file bytes are immutable. A new derivative may reference them but may not replace them. `TRANSFORM_ONLY`: manipulate approved pixels only using declared transforms. `GENERATIVE_ZONE`: new art may appear within a declared mask. `DERIVED`: assemble approved sources deterministically.

Separate **semantic identity** (face, silhouette, material, style, form differences; visual assessment) from **pixel identity** (exact RGBA in a declared region; executable comparison). A prompt or selection mask cannot guarantee exact preservation. OpenAI's Images help page explicitly warns edits can extend outside selection. For an exact lock, restore source pixels outside the edit mask deterministically, then measure the result. If a new pose requires changing a locked area, stop and expose the conflict; don't quietly widen the mask.

Opaque image IDs and remembered descriptions are not reference files. Require accessible artwork before edits. Store SHA-256, form/view, source role and approval provenance. Do not generate new character art with Python, SVG or CSS. Synthetic test pixels are permitted only in QA fixtures, never delivered as character art.

## Forms and anatomy

Multi-form characters share semantic invariants, not necessarily pixel geometry. Orange, blue and fumes each use their actual approved master. Allowed differences are explicit. A flame with transient limb shapes is not silently given permanent human anatomy. A flattened master is not a rig. Start whole-body; layer extraction or painting is a separately declared production action, subject to current instructions.

## What the executable checks can establish

Frame dimensions and RGBA mode; actual transparent background; foreground bbox; lowest row with alpha strictly greater than a configurable threshold; occupied edge/padding faults; reference-height tolerance; frozen-region delta count; frame count and timing length; input/output hashes. Pivot is manifest registration metadata, not something a PNG contains. Alpha interpretation must be declared and visually checked on light/dark backgrounds; arbitrary premultiplication cannot be proven or repaired from pixels alone.

The example profile uses 512×640, pivot (256,576), and baseline measured at alpha >128. Grounded frames require y=575. A provisional airborne allowance of up to 12 px gives y in 563..575; confirm it against the actual order before production. Airborne frame indices must come from the current animation brief, never from this template. Apply baseline to the body/support surface, not detached smoke or screen effects. Never pull an airborne frame down merely to make the geometry checker green.

Tolerance values are profile data. Height reference is measured from the actual approved master, not an invented pixel count. Uniform alpha/palette patterns, checkerboard backgrounds, missing feet and dark outlines still require visual inspection. Bounding-box PASS is not identity or gait PASS.

## Promotion and repair

Use SOURCE → GENERATED → TECHNICAL_PASS → VISUAL_PASS → APPROVED_FOR_SCOPE. User approval is required at identity change and final delivery if specified; same-model review is labeled as such. Do not equate token or JSON receipt presence with a trustworthy reviewer.

Every verdict binds to exact output hashes. Change a source and invalidate only its dependent jobs, composites, previews and exports. A shared master legitimately invalidates more. Keep prior revisions and their actual verdicts. Dependent acceptance cannot be recycled after content changes.

Fix extraction/registration/encoding deterministically. Repair artwork only within permitted regions, one bounded revision per failed unit before changing strategy. Reject repeated style drift rather than weakening the acceptance rule.

## Pixel-to-motion bridge

Source measurement is repeated at acceptance and bound to the current contract.
The observed artifact/form/state/count and absence of forbidden content must be
recorded from actual visual inspection, not copied from desired values.
Expected-empty rectangles detect nonzero alpha in gutters; a PNG can contain
transparency and still have an unwanted tinted background.

A reviewed crop map preserves reference anchors and ONE shared scale. Do not fit
each pose independently or ground an airborne pose to its lowest current pixel.
Do not confuse consistent scale with constant flame height. Set height tolerance
from the actual motion requirement; dynamic flames may change bounds naturally.

`pixel_lock` in an animation contract requires a supplied final-size RGBA source
and binary L mask. The build restores locked pixels after registration and measures
each frame. It preserves pixels, not unobserved anatomy, continuity or seam quality.
Unexpected duplicate adjacent frames block release unless explicitly declared as
holds; different frames and seam pixel deltas still do not prove good animation.
