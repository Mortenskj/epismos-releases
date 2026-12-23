# Layered animation production

## Why this is a separate path

For a user requesting independently animated eyes/mouth/FX, a source strip with baked facial expressions is NOT the requested deliverable. Select `petmos.layered/1`. Do not send an omnibus sprite-sheet prompt to the native image tool as a substitute.

The compositor is deterministic: it can only move, clip and composite **actual supplied pixel assets**. It cannot discover a flattened character rig, clean a face, paint replacement pixels, generate a new eye/mouth sheet, or guarantee that the host will select this path. Required missing artwork stays a real dependency, not a reason to fabricate layers with Python shapes.

## File contract

Use `templates/layered-animation.json` as a schema example. The real file lives inside a user-authorized run directory; all paths are relative to the run and must point to actual PNG assets. Every source has `{path, sha256}` bound to the exact bytes. **Do not copy placeholder IDs or hashes into a live job.** Build face/body layers only after inspecting their actual visual contents and shared registration.

- `schema: petmos.layered/1`, `character_id`, `form`, `state`, `geometry`, `timing_ms`, `airborne_indices`, `loop`, `profile`, `review`, and ordered `tracks`.
- `profile: expressive` requires at least 12 output frames, one changing body track, a separately changing eyes track and a separately changing mouth track. `basic` has no minimum facial-track count.
- Each track uses `id`, `kind` (`coal_base`, `body`, `eyes`, `mouth`, `fx`, `other`), unique ascending `z`, `keys` (real registered full-canvas RGBA files), `timeline` (source-key index for *every* output frame) and `offsets` (integer XY for *every* output frame). Source keys can be reused without regenerating artwork.
- `coal_base` means a single constant actual source image, key 0 at XY (0,0) on every frame. No coal jitter.
- Face tracks `eyes` and `mouth` MUST `follow` a preceding `body` track and have actual binary `clip_masks` (full-canvas L PNGs) plus a per-frame `mask_timeline`. Masks follow the parent body offset; facial features can have extra independent offsets. A face still needs owner-accepted anchors and masks; don't invent them.
- Explicit `review` attests real manual source review with nonblank provenance. `expressive` also requires `body_face_cleared: true` and `body_face_clear_evidence` to prevent a doubled face; a flag by itself does not *prove* artistic quality.
- Frames are time-sampled from track timelines; multiple independent animation rhythms can combine into more unique output frames. Merely repeating identical frames cannot satisfy expressive motion.
- The template uses 512×640 RGBA, pivot (256,576) and baseline y=575 as an example. Take the real values from the actual source geometry. Do not force exact silhouette height in every flicker unless the owner explicitly requests that constraint.

## Current workflow

```
python "$SKILL_DIR/scripts/layered.py" next "$RUN" --spec layered-order.json --output work/coal-idle-layers-r1
python "$SKILL_DIR/scripts/layered.py" check "$RUN" --spec layered-order.json
python "$SKILL_DIR/scripts/layered.py" render "$RUN" --spec layered-order.json --output work/coal-idle-layers-r1 --target frames-v1
```

`check` confirms structural completeness/real hashes. `render` composes supplied layers; measures geometry and temporal duplicate/loop diagnostics; produces actual PNG frames, `petmos.animation.json`, `technical-qa.json`, contact sheet, an HTML motion player, source layers, `layered-provenance.json`, and a **DRAFT** ZIP. It never claims image generation, human approval, or a tested application runtime. The new files must be visually reviewed with real playback before approval.

### Release

Before `bundle.py release` of a layered package, the exact reviewed package index SHA-256 must be in the approval, along with the original `identity`, `motion`, `edges` checks **and** `layer_alignment`, `facial_expression`, `layer_identity` all `PASS` plus nonempty `layer_evidence` from actual playback. Large loop seam additionally requires explicit seam acknowledgement. No user approval = keep DRAFT.

### Missing or flattened sources

If only a flattened character exists, inspect whether independent face and clean-body reference assets actually exist. If not, do NOT pretend that splitting by PNG crop recreates a layered master. Instead make the **smallest truly missing illustrated source** through the available native image tool, grounded in the source art. A generative edit may drift, so lock approved pixels with code and check. If the image tool ends the turn, persist the active shot and resume on the next real user message; say that complete layered animation is NOT_RUN. Never substitute an evolution poster or claim a static source as an animated deliverable.

### Known limits

All tracks are full-canvas, manually registered; clipping masks are binary and translate with the parent but are NOT deformable face meshes. This is a faithful layering baseline, not a skeletal deformation engine. Pixel QA is not a substitute for looking at movement, style, and identity on both light and dark backgrounds. Use the `source_strip`/`master` paths for other requests.

`next` is read-only: it returns `DELIVER_EXISTING_LAYERED_DRAFT` if the saved
package still matches the exact source spec and indexed files, or
`RENDER_REGISTERED_LAYERED_ASSETS` when all actual inputs exist. Otherwise it
returns `BLOCKED_NEEDS_SOURCE_OR_REVIEW` with a specific failure and does NOT
automatically order more images. In particular, the next user message after a
turn-ending image call should first ingest that output, not purchase another
source image by default.

## Portable layer sources

`layered-spec.json` in an exported draft resolves its source paths inside that
package. `original-layered-spec.json` preserves the original run recipe for
provenance; do not execute it as the portable recipe. Copy sources unchanged,
rewrite paths only, and re-render the portable recipe to test an actual round trip.

Optional `fx` and `other` tracks may have `enabled: [true, false, ...]`, exactly one
boolean per frame. Disabled frames draw no pixels. Essential body/eyes/mouth
tracks cannot disappear using this flag; drawn closed-eye variants remain real art.

The compositor estimates source caches, frame diagnostics and scratch buffers
before decoding. Its 256 MiB estimate ceiling is a conservative local bound, not a
measurement of Python process peak memory. Oversized plans need a smaller bounded
source job; no silent downscale. Grounding/airborne frame indices remain explicit.

## Missing-art dispatch — isolated layer sources

The existing shot queue now accepts `artifact_type: layer_source` and one
`layer_role: eyes | mouth | body | coal_base | fx`. Use the incomplete
[isolated-layer template](../templates/layer-source-contract.json), populated
with the actual brief, approved identity reference and source pixel needs.
`deliverable` must be `source`. A pair of eyes is one expression group, not two
characters. One source may contain 1–8 isolated groups; multiple groups require
one horizontal row and measured transparent gutters. Do not include final
animation timing/geometry fields in this source request; retain those in the
active `petmos.layered/1` order.

Run `production.py prepare`, inspect the resulting specific-part instruction,
record the real semantic review, then use `queue.py reserve` before the actual
native image call. The request must not ask for full characters. Existing
reference, budget, source-byte and exclusion gates still apply. Source acceptance
also records observed `layer_role`, `layer_isolated: true`, and concrete
`layer_evidence`; a body source additionally needs observed
`body_face_cleared: true`. These are host visual observations, not an automatic
semantic classifier. Never fabricate them.

An accepted layer-only queue returns `REGISTER_ACCEPTED_LAYER_SOURCES`, not a
completed animation. Review and register existing pixels into actual full-canvas
layer keys (using the importer as needed), update the real layered spec, and run
the compositor. Until suitable body/face artwork exists, missing layers remain
explicit; no rig or face clearing is recovered merely by writing a JSON field.
