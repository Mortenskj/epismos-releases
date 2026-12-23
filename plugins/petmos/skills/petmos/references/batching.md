# Bounded image production and resume

## Budget is per host boundary, not per tool call

Default planning assumption: at most **10 generated output images per actual user turn**, from one user's observation, not independently reproduced. This is a conservative policy, not a verified universal Images 2.5 limit. Host limits, current quota, per-call maximum and per-turn allowance are different fields. Use the lower known applicable bound; when scope is unknown, do not reset the ten-image allowance between calls.

Default reserve: **8 planned new outputs + 2 repair outputs**, configurable before the run. The reserve is a heuristic, not a measured optimum. It is a ceiling, not a target. Low quota may reduce it to one or zero. Never spend ten just because ten are allowed. An attempt consumes the number of outputs requested even on failure or timeout; count uncertainty conservatively until the host establishes otherwise.

A call with `n=4` counts as four output images, not one call. Use `n` only if that field is actually supported; do not infer that it supports four unrelated prompts. Four poses within one image are one generated source image but four extracted frames. Keep `generated_outputs`, `tool_calls`, `extracted_frames` and `derived_frames` distinct.

## Make each source image useful

Prefer reusing approved masters and approved source rows. Mirroring is allowed only when identity, lighting, prop handedness and temporal order survive. Mirror frames in place, never reverse frame order by mirroring the whole strip. Do not recolor a form or invent new anatomy without authorization.

One source image can hold a small, coherent pose family for one form/state/view. Default initial packing is 2–4 poses, expanded only after actual extraction/quality evidence; existing proven row layouts may retain their frame count. Do not put multiple unrelated forms, directions or materials in one job. Never generate the entire final runtime atlas in one go.

Resolution lower bound: `ceil(required_frames/poses_per_source)` is only an image-count estimate. Before choosing `poses_per_source`, test planned cell space, gutters and actual output-resolution support. After generation measure each extracted crop; no silent severe upscaling, clipped feet, detached flames or baseline loss. An overcrowded strip fails even if it uses fewer outputs.

Keep a shared scale and registration across a state. Preserve intentional jump displacement. Use target-size canvases only at deterministic extraction/composition, not as a promise the generator will output exact PNG geometry. Honor the user's no-cutout or transform-only constraints; packing is not permission to change their representation.

## Queue protocol

1. Freeze the request, source hashes, reference identities, dependency graph, output count and allowance in `queue.json`.
2. Reserve exact job IDs immediately before dispatch. Persist a reservation ID and attempt budget before invoking generation. Do not reserve unready dependents in the same batch as their unreviewed master.
3. Ingest returned artifacts into new revision paths, bind each to its reserved job and checksum, and record failed/partial results. Unassigned outputs go to quarantine and are not accepted.
4. Accept only with real technical checks and visual notes. Parent outputs must be accepted before child work starts.
5. On a timeout or lost response retain `RESERVED`/`UNKNOWN_RESULT`. Reconcile the actual outputs before retrying; do not blindly submit again.
6. On a real new user message, begin a new host turn with its provenance. A fabricated turn ID is forbidden. Resume completed work by receipts; hashes alone do not prove visual quality.
7. At a true host pause, save a checkpoint bundle containing queue, brief, existing assets and receipts. “Continue” resumes; it never enlarges the agreed scope or authorizes new forms, new services or unbounded retries.

The helper is a single-writer local controller. It enforces recorded data, not the truth of host events or a human approval claim. An interrupted reservation is deliberately conservative. No exactly-once guarantee can be made for an external image service without an actual service idempotency contract.

An individual job must fit the frozen per-call and new-output allowance; split an oversized job before starting rather than leaving it permanently blocked. A TOTAL_BUDGET_EXHAUSTED gate requires an explicit scope/budget decision, not another automatic continuation. The queue cross-checks its counters against dispatch history, including failed revisions; checksums alone are not consistency or truth proofs.

## Current-shot integration

The queue's own generation reserve now requires a current-shot ticket and
semantic review, produced from the frozen artifact_contract. Existing generated
outputs are reconciled/reviewed first; accepted source pixels go through
production.py build even with no image budget left. The helper itself does not
call the image tool or ensure the assistant uses it.

Single-shot generation is bounded to one output image per job; a plan can contain
separate authorized jobs. Source frame count is not billed-image count. The
connected importer supports up to eight reviewed source poses, but 2–4 remains
the default until actual spacing/detail supports more. No eight-pose guarantee.
