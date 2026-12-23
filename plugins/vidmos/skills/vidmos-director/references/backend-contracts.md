# Backend contracts · research checked 30 October 2026

## Separation of layers
Intent/brand/shot records are canonical. A backend is replaceable execution. Its documented feature, current account access, actual submitted job, returned media, accepted take and delivered file are different observations. No external backend below was installed, connected or executed in this hardening run.

| Route | Appropriate use | Required evidence before execution | Boundary |
|---|---|---|---|
| Bundled local FFmpeg | Original clips/stills; straightforward cuts, crops, simple text and sound | Actual local files; FFmpeg/ffprobe and Pillow for text; validated manifest | No tracking, roto, 3D, HDR transform, speech recognition or generative footage |
| Remotion | Rich code-driven graphics, reusable layouts, exact text, UI demonstrations | Working project/runtime, current library docs, licensing and render test | Skill instructions alone are not an installed renderer [S11,S12] |
| Hyperframes | HTML/GSAP motion compositions | Working runtime and successful seek/render test | A browser animation is not yet an MP4 [S13] |
| Professional NLE | Complex timelines, colour-managed finishing, sound/edit interchange | Real callable editor or explicit human handoff | Do not invent Premiere/Resolve project compatibility [S03,S04] |
| Palmier | Agent-driven local timeline where supported | Current app/platform/license and a real local connection | No remote/mobile entitlement inferred from its README [S14] |
| Runway / Veo / other generator | Authorized new shots or supplementary synthetic footage | Exact model/mode/input support, account, budget, upload permission, task receipt | Reference capability does not guarantee identity/product preservation [S09,S10] |
| Shotstack / Creatomate | Hosted template/JSON rendering and scalable delivery | Verified contract, private asset transport, spending scope, idempotency/reconciliation | Alternatives researched, not adapters shipped [S15,S16] |
| OpenTimelineIO | Interchange when a real adapter is needed | Official library and tested round-trip into the target editor | A shot-list JSON is not OTIO or an NLE project [S17] |

## Mutable provider contract
Record: provider, exact endpoint/tool, model/version, surface, permitted input roles, duration/resolution/audio support, estimated cost and unit, budget cap, upload scope, output status/retry behavior, storage/retention and current evidence date. Fail only the dependent operation when this is missing. Never silently migrate an accepted job to another model.

Google's retrieved Veo documentation has an internal note/example conflict about endpoint naming. Flow's feature page was search-readable but returned429 when opened at final verification. Treat precise endpoint/feature combinations as requiring runtime verification, not as implemented integrations.

## Delivery state
PREPARED -> SUBMITTED -> MEDIA_RETURNED -> TECHNICALLY_CHECKED -> CREATIVE_REVIEW -> RELEASE_APPROVED -> RECIPIENT_CONFIRMED. These are conceptual states, not a deployed backend. A provider operation ID is not a prompt revision; a receipt hash is not proof of legal clearance.
