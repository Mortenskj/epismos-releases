# Deliverables and target boundaries

The normal-chat output is a **local asset package**, not a registered ChatGPT pet and not automatically a runnable desktop companion.

`frames-v1`: approved RGBA frame files, `petmos.animation.json` describing states/frame order/timing/registration, a self-contained HTML contact/motion preview, and measured QA. It preserves arbitrary profile geometry. It does not invent a consuming application's JSON schema.

`ember-assets-v1`: the same handoff package with one stricter rule: a release needs the character's measured reference height. The name comes from the first character it was made for. Read the consuming application's own animation format before producing an adapter for it; until then mark that integration NOT_RUN, not compatible.

Package approved assets only when all required tests/reviews have passed. Otherwise deliver a conspicuously labeled DRAFT with missing checks and exact pending units; never silently omit required outputs. Generated work-in-progress files and production checkpoints must be kept separate from release-ready exports.

The exporter may render a preview for inspection before approval. A preview is not approval; the final acceptance receipt must name the exact preview/frame hashes. HTML is a deterministic player for generated pixels, not a code-drawn character. It can be reviewed locally without a server. Some chat/mobile surfaces require opening the file in a browser; native inline playback is not promised.

No binary data is embedded in a large character-spec document. Assets stay as files with relative safe paths, hashes and lineage. Preserve source raw images alongside derived work in the checkpoint, not necessarily in a small final runtime export.

## Connected build

Use production.py build/release for current-shot animations. It binds scope,
source, crop map, derived frames, previews and release to the same job. The
underlying bundle.py exporter remains available for already prepared frame
packages; it is not an alternative way to bypass current-shot source review.

A DRAFT ZIP is produced for feedback before final approval. A registered frame
package is not the raw source-strip PNG. Do not declare the task complete while
required playback or packaging is missing. Checkpoints now include current-shot
dispatch records and recorded build/release histories, not unrelated files.


## Layered local handoff

`petmos.layered/1` produces independent pixel-source tracks and an actual 12+
frame composited preview. The DRAFT ZIP includes the real body/eyes/mouth/FX
sources, clip masks, exact hash-locked spec, the final frame PNGs and motion
review player. Source layers are NOT new illustrated art created by code. A
layered release requires separate evidence for layer registration, expressions
and layer identity, in addition to geometry/temporal checks. This does not
claim integration with a consuming application or a host-enforced tool gate.
