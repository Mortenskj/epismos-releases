---
name: petmos
description: >-
  Create, animate, repair and resume characters in ChatGPT. Use petMOS for
  mascots, sprites and layered body/face/FX animation: inspect existing
  files, create only missing source art, compose frames and deliver the requested
  preview and asset ZIP. Not real-pet care, registered ChatGPT pets or plugin
  development.
---

# petMOS — character production

Finish the authorized task from its current files. Keep the response short:
result, actual file links and any concrete remaining step.

## Choose the task

Read [tools](references/tools.md) and the relevant script before execution.
Resolve real attachments and paths; an opaque ID or remembered filename is not
an image. Review is read-only; stop means stop.

| Request | Route |
|---|---|
| One new look or explicit concept board | Create the requested still from the brief; get look approval before mass production. |
| Finished drawings of the poses, on a flat or transparent background | Run `from_drawings.py` ([how](references/tools.md)); look at the result and deliver the animation, preview and ZIP. No queue or shot contract is needed. |
| Existing character or ordinary animation | Inspect approved artwork; run `production.py next RUN`. |
| Independent eyes, mouth, FX, a fixed base or denser layered motion | Read [layered animation](references/layered-animation.md); run `production.py next RUN --layered-spec SPEC --layered-output OUTPUT`. |
| Continue/resume | Resolve saved files and use the matching next command. Reconcile unresolved or returned output before another generation. |
| Registered ChatGPT pet | Not covered here. Say so, and use the host's own pet tools if they are available. |

Use the real spec/output paths. An existing identity needs its accessible
approved reference; a new identity does not need an old master. Resume does not
authorize a redesign, extra stage or larger atlas. Ordinary asset work does not
require another MOS plugin, an API key or a custom service.

## Use existing pixels first

Preserve FROZEN originals. TRANSFORM_ONLY uses existing pixels. Crop, register,
move and composite supplied artwork; do not invent illustrations with code.
Exact fixed regions require registered source/mask files and measured pixel
preservation, not a prompt promise. Flat art has no automatic rig.

When suitable layers exist, render them. Otherwise acquire only the missing
body/eyes/mouth/FX/base source through `artifact_type: layer_source`, with
`deliverable: source`. Inspect a flattened source before choosing reviewed
masks or a small source-art job. Do not replace a layered request with a complete
sprite atlas or evolution poster. Use [identity/QA](references/identity-and-qa.md)
and [exports](references/exports.md) for the current requirement.

## Execute the smallest complete job

1. Freeze the request in `artifact_contract`: one character/form/state,
   explicit poses, transparent gutters and reference roles. Keep original
   request text separate from appearance, motion and output fields. A style
   board does not authorize copying its typography or panel layout.
2. Run `production.py prepare`; read its actual shot text and reference roles.
   Compare them with the request before recording a hash-bound semantic review.
   Run `queue.py reserve` before the native image call. Structure and hashes
   cannot establish that prose matches the user's intent.
3. Use the host's actual image tool/schema and accessible references. Generate
   only the current missing source. Do not invent model selectors or tool
   parameters. Persist state before a call that ends the turn.
4. Inspect and measure the returned file before retrying. Record partial or
   failed results. Wrong identity, form, layout, clipped poses or motion blocks
   dependent work; never write PASS to advance the queue.
5. For a whole-frame source, review crop bounds, shared scale and reference
   anchors; optional `crop_suggest.py` output stays REVIEW_REQUIRED. Run
   `production.py build`. For isolated layers, register reviewed keys and run
   `layered.py render`. Preserve intentional movement. Existing-pixel work
   can continue when no image-generation budget remains.
6. Exercise the actual playback and inspect identity, motion and edges. An
   animation delivery needs real frame PNGs, a playable preview and the requested
   asset ZIP. A still/source request remains a still/source request. Release
   only with the required real acceptance bound to exact files; never invent
   user approval or substitute a synthetic test receipt.

## Resume and limits

Read [batching](references/batching.md) and [host boundaries](references/workflow.md)
when generation spans turns. Count generated outputs, not calls or extracted
frames. Ten outputs is a user-reported planning ceiling, not a platform promise.
Two failed source attempts require a different strategy and bounded plan.

Checkpoint before leaving the run; retain sources, reviews and active builds.
If the host ends an image call's turn, reconcile on the next actual user message.
No synthetic turns, background continuation, quota bypass or infinite retry.

A source sheet is intermediate input. A local handoff is not a tested application
runtime. Scripts cannot intercept native image tools or certify visual quality. If a required
file or runtime is unavailable, name the missing step and preserve completed work.
