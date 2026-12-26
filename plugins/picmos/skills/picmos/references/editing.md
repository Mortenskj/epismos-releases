# Source-bound editing

Before an edit, identify and inspect the real source. "The approved image" is not an
asset until a usable image exists in the current conversation or an authorized source
has been read. Do not generate a replacement from memory. For the user's likeness,
request their actual image when absent.

Keep one working contract: source, requested change, mutable region/meaning, protected
content, necessary integration, allowed global transforms, exact text/marks, crop/aspect,
output and the validation class. This is working data, not a compulsory user form.

`EXACT` is appropriate only to a measured same-grid operation. `REGISTERED`, `PERCEPTUAL`,
`SEMANTIC`, `IDENTITY` and `APPROVED_TEXT_MARK` describe other distinct tests. Matching
size or a low global difference does not prove identity or semantic preservation.

“Only change X” protects meaningful non-X content. Integration permission is narrow:
for example the removed object's shadow, or a necessary reflection at a replaced surface.
It is not permission to re-light the whole scene, polish the face, alter the camera or
retype a logo. Explicit unchanged crop is a lock, even when a different crop looks better.

An explicit lock on subject lighting also prohibits edge-light or reflected-colour
changes on that subject. Integration allowances in older source notes do not override
that lock. If the replacement cannot be integrated within it, preserve the source and
state the specific conflict; do not quietly expand the edit.

Reference roles are independent: SOURCE_MASTER, IDENTITY, COMPOSITION, STYLE, MATERIAL.
Do not copy every attribute from every reference. Conflicting sources need a clear role
assignment; only a material unresolved conflict requires a question.

A latest explicit user change supersedes an earlier lock only on the named dimension.
Keep approved and rejected candidates separate. Resume from the approved source, not the
most recently produced failed edit. Do not recursively grade and sharpen drift away.

The optional `scripts/contracts.py` checks declared work-order fields. A caller-provided
source ID is not evidence of a real photo: supply the resolved IDs only after actual
source inspection. The helper does not interpret natural-language requests or call a
model. Pixel-exact work requires a suitable measured route, not a stronger prompt.

The optional `resolve_references` helper checks declared role/ID mappings against the
caller's real-source list. Multiple role references may coexist, but two competing source
masters require resolution. Source IDs are not proof that the native tool received the
image. A style reference does not authorize copying its objects, text or composition.

## Optional exact-grid patch assembly

`scripts/preserve.py` supplies `composite_exact` when Pillow is already available.
Use it only for a real same-grid source/patch and an explicitly approved binary mask.
It is not segmentation, inpainting, harmonization, face recognition or an image model.
It rejects an empty or feathered mask rather than silently broadening the edit. It also rejects 16-bit colour and a PNG
transparency key; convert to 8-bit RGBA first when that is authorized. The
protected-pixel count matters: a full-frame mask protects nothing. Unchanged output is
reported as a no-op, not a successful requested edit. Visual integration remains a
separate review. Never synthesize a mask and describe it as user-approved.

The helper supports matching RGB/RGBA grids; all decoded channels are compared, including
RGB under transparency. ICC bytes must match (or both be absent); equality does not prove
that the profile is valid. Nontrivial EXIF orientation requires a separately authorized
normalization, not an invisible rotation. The helper never promises semantic alignment
from equal dimensions. Binary patch replacement does not feather or harmonize boundaries.

For actual file output, use `compose_files` or the helper CLI only on explicitly selected
local files. It requires static PNG, matching RGB/RGBA source and patch, a mode-L binary
mask and a new `.png` output. Local limits: 25 MiB per file and 16 million pixels. These
are helper limits, not image-model limits. It does not overwrite, resize, convert or
rotate inputs. New PNGs carry ICC only; other ancillary metadata is not promised
preserved. Source bytes remain unchanged. Output pixels and ICC are read back before a
receipt is returned. No-op edits and zero protected pixels remain visible in that receipt.

## Revision continuity without automatic memory

Keep a compact task-local source/decision record only as needed. `scripts/state.py` can
reduce caller-bound user decisions: a newer rejected candidate cannot displace the latest
still-approved source; a retracted approval is no longer active; a missing approved source
is not replaced by a convenient alternative. Latest explicit user instructions supersede
only the named dimension. Assistant approval never becomes owner approval. The helper
cannot authenticate a message: its evidence strings must bind real user decisions.
It does not save files, memories, identities or facial features and is not required for
ordinary one-shot images. Export a continuing-project record only when requested.

## Soft integration and diagnosis (optional, actual files only)

When binary replacement gives a materially hard seam and soft integration is authorized,
`blend.py` offers a separate route: an L weight mask (0–255) lies entirely inside a binary
L support mask. The support defines the full region allowed to change, including any
integration fringe. Never widen it silently. The source and patch must share RGB/RGBA
grid, orientation and ICC bytes. Mask approval remains a caller-bound user decision;
these scripts do not create it. The original binary `preserve.py` contract is unchanged.

This operation is **premultiplied-alpha crossfade in encoded channels**, not source-over,
linear-light color management, segmentation, harmonization or a photorealism guarantee.
A color-critical workflow may require a separately authorized color-managed editor.
The helper refuses weight outside support and preserves all decoded channels outside it.
It reports exact no-op separately; full-frame support has zero protected pixels.
Use real source/patch/masks and a new PNG destination, then inspect the seam visually.

`compare.py` reads actual source/candidate files and optionally the authorized support.
It locates decoded-pixel changes, including RGB hidden beneath alpha=0. A changed bbox
helps locate a repair; it is not a semantic detector. Different grids, modes, orientations
or ICC bytes are not silently normalized. RGB PNGs with different transparency keys
are incomparable, even if neither key selects a pixel. Missing support is NOT_SPECIFIED and full
support is NO_PROTECTED_PIXELS. A successful requested change and person/product identity
remain separate visual questions, even when outside-support pixels match.
