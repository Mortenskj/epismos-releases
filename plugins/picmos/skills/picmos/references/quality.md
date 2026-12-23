# Image QA · observe before declaring

Use only checks whose failure matters for this artifact. Hard constraints are checked
early; heavy aesthetic critique follows a concept. Quality is not one universal score.
A successful tool call, a longer prompt or a "verified" caption inside an image proves
none of the image's content. Never generate a report graphic as substitute evidence.

## Inspect at the right levels

**Whole image / intended size:** premise, visual hierarchy, silhouette, readability,
composition, crop, object count and whether the image does its job. A thumbnail check
is useful for a thumbnail; it is not sufficient for packaging text or a face.

**Relevant details:** anatomy and identity, lettering, seams/edges, occlusions, reflections,
contact shadows, geometry and repeated textures. Only inspect meaningful areas; perfect
noise statistics cannot rescue wrong content. A photorealistic face is not proof of
likeness to the supplied individual.

**Actual bytes when available:** dimensions, format, real transparency, orientation,
colour/profile handling, dependencies, and pixel preservation where EXACT applies.
Presence of an alpha channel is not enough: it may be wholly opaque, or a painted
checkerboard may remain visible. Measured pixels do not prove semantic mapping.

## Keep independent criteria independent

For edits, score the intended change and non-target preservation separately. An untouched
source preserves perfectly but fails a requested edit. A beautifully changed object can
still fail if the face, crop or label drifted. Do not hide either failure in an average.

For creation, separate brief compliance, scene plausibility, craft, relevance and
interchangeability. Conventional images are not automatically failures. Apply the
specificity review only against the actual purpose; do not maximize novelty.

Source/control checks are separate from aesthetic review and owner approval. The optional
`assess_checks` helper only validates declared evidence/status coverage. It does not
authenticate a reviewer, see an image, verify a source, or validate originality.
No required check, a missing result or UNKNOWN must ever yield a complete PASS.

## Smallest justified repair

Name the observed defect and its location. Correct the smallest responsible dimension.
Preserve everything else, including choices that merely differ from your taste.
Do not reinterpret "make sharper" as inventing texture or recovering documentary fact.
When an edit drifts, compare against the approved master; do not compound repairs on
an already degraded candidate. More grain, fog or sharpening is not fidelity restoration.

Use the user's explicit iteration budget. Without a requested repair budget, one targeted
repair is a sensible working default, not a platform limit. Further material failures
should be surfaced or routed differently, not hidden by endless resampling.
Stop when the useful objective is met. A passed file check never closes an unrun native
image-quality or user-preference test.

## Current external support, bounded

OpenAI's image guide recommends explicit subject/composition/style/constraints and
separate edit changes from preservation. The native Images FAQ explicitly warns that
edits may extend beyond a selected area. GEditBench v2 separates visual consistency
(identity/structure/semantics) from edit execution. GenEval motivates checking individual
object/count/position/colour relations rather than relying only on a holistic score.
These sources support the checks, not the effectiveness of picMOS as a whole.
See [research and source status](research.md).

## Task-specific review and candidate identity

Use [the review playbook](review-playbook.md) to select relevant observations, not to run
six families on every picture. The optional `bound_review` helper binds declared checks
to actual PNG candidate/source hashes. Its usable-record result means binding and
coverage only; reviewer identity, observation truth and quality remain unvalidated.
Recheck dependent findings after a candidate changes, including at the same filename.
