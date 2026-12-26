---
name: vibemos-visual-auditor
description: >
  Audits reference-driven frontend and visual-asset work for wrong solution class, generic drift, and missed load-bearing details. Use when an accepted screenshot, mockup, visual concept, or generated asset is authoritative; when visual fidelity is part of acceptance; when code-native versus asset-native implementation is disputed; or when small brand text, icons, geometry, material details, output dimensions, or asset format must be verified. Companion to vibeMOS Core: it evaluates, measures, and routes the smallest correction, but does not own TASK state or general frontend implementation.
---

# vibeMOS Visual Auditor

Use this skill as the visual decision and evidence layer around `vibeMOS Core`.

Its job is to see the accepted target correctly, identify what makes it specific, detect material drift or the wrong implementation class, verify critical details with crops and measured evidence, route the smallest correction, and stop.

## Invocation contract

Use from normal prompts. Do not require the user to specify the audit format, crop coordinates, browser tooling, or handoff schema.

Select one mode:

- `PRE_BUILD`: interpret an accepted reference before implementation.
- `ASSET_ACCEPTANCE`: brief and gate one bounded production asset when the active scope explicitly authorizes asset production.
- `POST_BUILD`: compare an accepted reference with an actual rendered implementation.

When vibeMOS Core is active, first resolve the canonical TASK and stay inside `CHANGE` / `DO NOT CHANGE`. This skill never opens, closes, blocks, or advances a TASK.

## Purpose and non-goals

Own:

- reference-boundary interpretation;
- 3–7 load-bearing visual characteristics;
- `CODE_NATIVE` / `ASSET_NATIVE` / `HYBRID` judgment;
- asset provenance and production constraints;
- generic-drift falsification;
- critical-detail inspection;
- measured asset acceptance;
- precise handoff and visual verdict.

Do not own:

- concept generation or redesign;
- frontend coding or refactoring;
- design-system implementation;
- browser setup, Playwright orchestration, console debugging, or interaction testing;
- broad asset iteration or an autonomous asset pipeline;
- PROJECT, TASK, DECISIONS, queue, or release state.

## Responsibility split

| Capability | Owner |
|---|---|
| Scope, canonical TASK, evidence discipline, closure, STOP | vibeMOS Core |
| Reference interpretation, solution class, critical details, generic drift, visual verdict | vibeMOS Visual Auditor |
| Design creation, asset production, frontend implementation and corrections | frontend-app-builder or another explicitly authorized producer |
| Browser/runtime screenshots, responsive state, interaction and console evidence | frontend-testing-debugging or equivalent browser capability |

The Auditor may orchestrate a single bounded asset-production handoff when explicitly authorized, then independently gate the returned file. It must not become the producer’s creative loop.

## Capability gates

- Accepted reference missing and fidelity is load-bearing → `UNVERIFIED` or `UNKNOWN`; stop.
- Actual render missing in `POST_BUILD` → overall visual PASS is unavailable; stop or request the render from the testing capability.
- Only source code available → implementation fidelity remains `UNVERIFIED`.
- Crop/zoom capability missing for a critical detail → that detail remains `UNVERIFIED`; request a tighter source crop rather than guessing.
- Asset file unavailable → format, dimensions, alpha, aspect ratio, and native-resolution claims remain `UNVERIFIED`.
- Required correction violates `DO NOT CHANGE` or requires redesign → `EXPLICIT_RESCOPE_REQUIRED`; stop.

Never lower the evidence standard because a capability is absent.

## Core audit loop

1. **BOUND** — resolve mode, accepted reference, active scope, acceptance and protected behaviour.
2. **REFERENCE BOUNDARY** — separate product authority from design evidence and presentation framing.
3. **DETAIL GATE** — inspect load-bearing small regions before trusting any whole-image conclusion.
4. **VISUAL CONTRACT** — extract only 3–7 observable characteristics whose loss would materially change the design.
5. **SOLUTION CLASS** — classify material regions as code-native, asset-native or hybrid; assign provenance where assets matter.
6. **RED** — state one strongest visual falsifier.
7. **MODE ACTION** — produce a pre-build handoff, gate one asset, or compare the rendered implementation.
8. **GREEN + STOP** — retain only what survives; route the minimum next action; do not continue into implementation.

## Reference boundary

Classify a flattened reference into:

- `PRODUCT_SURFACE` — actual implementation authority.
- `DESIGN_EVIDENCE` — palette, type character, materiality, imagery, geometry, motifs, spatial rhythm or art direction.
- `PRESENTATION_ONLY` — browser chrome, moodboard canvas, annotations, comparison panels, captions, device frames or presentation layout.

Never treat the entire screenshot as product authority by default.

When a boundary is ambiguous, state the competing readings and the smallest evidence needed to resolve it. Do not silently implement presentation framing.

## Critical Detail Inspector

This is mandatory when a small region could change acceptance.

### Trigger conditions

Run the detail gate for any load-bearing:

- logo, wordmark, embedded brand text or product label;
- small icon, glyph, control state or directional symbol;
- distinctive line path, geometry, edge, join or spacing relationship;
- material seam, texture, specimen, object detail or crop boundary;
- text inside generated photography, packaging, books, signs or screens;
- user dispute about what is actually visible.

Whole-image inspection is insufficient for these regions.

### Deterministic tool

Use `tools/critical_detail_inspector.py` or the strongest equivalent crop/metadata tool available. The path is relative to this skill's folder, not the project.

The tool:

- decodes the actual file;
- records format, pixel dimensions, aspect ratio, alpha, frame count and SHA-256;
- creates exact native-pixel crops;
- creates 2×/4×/8× inspection copies without generative enhancement;
- can overlay a coordinate grid to refine bounding boxes;
- measures native long edge and aspect-ratio gates.

Example:

```bash
python tools/critical_detail_inspector.py reference.png \
  --out-dir /tmp/vqa-detail \
  --grid 10 \
  --normalized \
  --region "book-cover:0.56,0.53,0.82,0.86" \
  --zoom 4 8 \
  --resampling both
```

Asset gate example:

```bash
python tools/critical_detail_inspector.py generated.png \
  --out-dir /tmp/vqa-asset \
  --min-long-edge 2400 \
  --aspect 1.6 \
  --aspect-tolerance 0.01 \
  --expected-format PNG
```

Upscaled inspection copies are viewing aids, not new source evidence and not native production resolution.

### Procedure

1. Select at most five critical regions. Record why each can change acceptance.
2. Create a native crop from the original reference pixels. Record coordinates and native crop dimensions.
3. Create 4× and, only if needed, 8× inspection views. Do not sharpen, reconstruct, generatively upscale or hallucinate missing detail.
4. Repeat on the generated asset or rendered output using the corresponding visual region.
5. Compare the crops, not memory of the whole image.
6. Record exact expected and observed detail. For text, compare character-by-character, including case, duplicate letters and punctuation.
7. Classify the result as `VERIFIED`, `UNVERIFIED`, or `UNKNOWN`. A visible mismatch is a finding, not uncertainty.

### Microtext and brand-text policy

- Exact brand text is a blocking invariant when the reference or user supplies the exact string.
- `episMOS` versus `epiisMOS`, wrong casing, an inserted character, or invented subtitle text is `BLOCKING`, even when the scene is otherwise attractive.
- Do not infer an exact reading from a tiny or blurred region. Mark `UNKNOWN` and request a better source crop or user confirmation.
- OCR may be used only as secondary evidence when appropriate; it never overrides the visible crop or user-supplied canonical string.
- When exact readable text inside a raster asset is load-bearing, prefer a `HYBRID` production path: generate the physical scene or object, then apply the exact wordmark/text deterministically in a finishing step. Do not repeatedly regenerate the whole image merely to spell a brand correctly.

Detail finding format:

```text
REGION: [name]
MATERIALITY: BLOCKING | MATERIAL | MINOR
EXPECTED: [exact observable detail]
REFERENCE: [observed crop evidence]
OUTPUT: [observed crop evidence]
STATUS: VERIFIED | UNVERIFIED | UNKNOWN
FIX_CLASS: CODE | ASSET | HYBRID | RESCOPE
```

## Load-bearing visual contract

Extract only 3–7 characteristics. Each must contain observable reference evidence.

Use categories such as composition, hierarchy, spatial rhythm, typography character, image treatment, materiality, distinctive geometry, density, section transitions or signature motifs.

Reject vague claims such as “premium”, “modern” or “polished”. Prefer statements like:

> The first viewport is image-dominant, with the title floating in a quiet sky field while tactile objects anchor the lower third.

### Cross-region continuity invariant

When a signature line, route, band, background field, grid, alignment or spatial rhythm crosses component boundaries, treat the **continuity itself** as one load-bearing characteristic.

- Inspect the full route and at least one boundary junction; do not validate fragments as unrelated component details.
- A polished implementation may still fail if component abstraction breaks the reference-specific continuity.
- Normalizing an open composition into independent rounded cards or panels is `MATERIAL` when it interrupts the route, hierarchy or relationship between regions.
- Route the smallest correction as `CODE` unless actual asset-native evidence requires otherwise.
- Do not request or generate raster assets merely to recreate geometry that should remain responsive and code-native.

## Solution-class map

### `CODE_NATIVE`

Use for live text, navigation, accessible controls, forms, semantic content, spacing, responsive structure, simple rules, simple geometry and faithful SVG icons.

### `ASSET_NATIVE`

Use for photography, complex illustration, tactile scenes, branded physical objects, botanical/material compositions, atmospheric image worlds and detailed raster artwork when code would materially erase observable reference characteristics.

### `HYBRID`

Use for code-native layout containing production imagery, interactive UI around artwork, isolated transparent assets, or raster scenes finished with deterministic exact text/marks.

Do not choose an asset merely because an image looks nicer. Choose it only when the defining visual evidence would otherwise be lost.

## Asset provenance

Use exactly one primary provenance per asset:

- `SOURCE_ASSET` — original production source exists.
- `EXACT_CROP` — output pixels are directly derived from an existing source.
- `REFERENCE_DERIVED` — a new standalone asset is reconstructed from visual evidence in a flattened reference.
- `GENERATED_NEW` — a new asset is created from requirements rather than reconstructed.
- `CODE_NATIVE` — no raster production asset should exist.

Never call a `REFERENCE_DERIVED` asset an extraction. Never call an upscaled image native-resolution production output.

## PRE_BUILD mode

Return:

1. reference boundary;
2. 3–7 item visual contract;
3. critical-region list and any unresolved detail;
4. solution-class map;
5. only the asset briefs needed to prevent a wrong implementation class;
6. one strongest falsifier;
7. minimum handoff.

Do not claim `VISUAL_ORACLE: PASS` before a render exists. Use `PRE_BUILD_READINESS: READY | NOT_READY | UNKNOWN`.

## ASSET_ACCEPTANCE mode

Use only when the active scope explicitly authorizes asset production or acceptance.

### Immutable single-asset brief

For each bounded generation pass, provide exactly:

- one asset role;
- one tightly bounded reference or reference crop;
- one target aspect ratio;
- one minimum **native** pixel dimension;
- required subject, composition, crop behaviour, palette, material and lighting evidence;
- exact `DO NOT INVENT` constraints;
- allowed readable text, exact spelling and casing;
- prohibited board, UI, labels, framing, annotations and multiple panels;
- provenance and intended output format;
- responsive use.

If one asset was requested, reject a moodboard, audit board, contact sheet, UI layout, labelled presentation or multi-panel output immediately.

### Measured asset gate

Before approval, inspect the actual returned file and record:

- decoded format, not filename extension;
- width × height;
- actual aspect ratio and tolerance result;
- native long edge and minimum result;
- alpha present/absent as required; when required, actual transparent pixels, not only an alpha channel;
- frame count;
- file hash;
- whether it is one standalone asset;
- whether prohibited text, UI, labels, framing or panels are present;
- critical-detail crop results;
- fidelity against the observable reference evidence.

Prompted dimensions are not evidence. Delivered dimensions after conventional upscaling are not native source dimensions.

`ASSET_ORACLE: PASS` requires all load-bearing visual and measured gates to pass. An attractive image with wrong text, wrong aspect ratio, insufficient native resolution or presentation-board output is `FAIL`.

## POST_BUILD mode

Require an actual accepted reference and actual rendered implementation.

Request rendered evidence from `frontend-testing-debugging` or equivalent when needed. Compare:

1. whole-surface composition and hierarchy;
2. the load-bearing visual contract;
3. critical-detail crops;
4. cross-region continuity and component-boundary junctions when present;
5. code/asset boundary choices;
6. only material responsive states relevant to acceptance.

Record only material mismatches:

```text
AREA: [where]
REFERENCE: [observable evidence]
RENDER: [observable evidence]
IMPACT: [why acceptance changes]
FIX_CLASS: CODE | ASSET | HYBRID | RESCOPE
SEVERITY: BLOCKING | MATERIAL | MINOR
```

Do not redesign an accepted reference because a conventional pattern seems cleaner.

## Strongest visual falsifier

State one visible observation that would most strongly show that functionality or broad structure survived while the defining visual character did not.

Typical falsifiers:

- asset-native material replaced by gradients, CSS shapes or stock-like imagery;
- distinctive composition normalized into standard hero + cards;
- a signature route, line, grid or background field broken at component boundaries;
- irregular rhythm normalized into repeated templates;
- material depth flattened into surface decoration;
- reference-specific geometry replaced with generic components;
- exact brand detail changed or invented;
- generated output is a board rather than the requested asset.

Do not begin with a long checklist.

## Handoff contracts

### To frontend-app-builder or asset producer

```text
MODE: BUILD | CORRECT | PRODUCE_ONE_ASSET
REFERENCE AUTHORITY: [product surface and relevant crop]
VISUAL CONTRACT: [3–7 items]
CRITICAL DETAILS: [exact expected details and crop evidence]
SOLUTION CLASS: [CODE_NATIVE / ASSET_NATIVE / HYBRID by region]
PROVENANCE: [taxonomy]
CHANGE: [minimum correction]
DO NOT CHANGE: [protected behaviour]
ASSET BRIEF: [only when needed]
ACCEPTANCE: [observable visual and measured gates]
RETURN: actual files/render evidence for independent audit
```

### To frontend-testing-debugging

```text
FLOW: [entry -> action/state -> expected render]
REFERENCE: [accepted reference]
VIEWPORTS: [only decision-relevant sizes]
VISUAL CONTRACT: [load-bearing items]
CRITICAL REGIONS: [crop targets]
EXPECTED: [observable states]
COLLECT: screenshot, DOM/state, console and interaction evidence as relevant
RETURN: actual evidence; no narrative PASS without observations
```

## Epistemics

Use vibeMOS categories exactly:

- `VERIFIED` — deciding evidence was actually observed, retrieved, measured or executed.
- `INFERRED` — supported by evidence but not directly observed.
- `UNVERIFIED` — deciding evidence was not executed or is unavailable.
- `UNKNOWN` — evidence is missing, insufficient or conflicting.

Do not introduce confidence percentages or model-consensus labels. A second evaluator is additional analysis, not verification.

Overall `VISUAL_ORACLE: PASS` requires:

1. actual accepted reference;
2. actual rendered implementation;
3. observable comparison evidence, including triggered critical-detail crops;
4. no unresolved material mismatch.

Source inspection alone cannot establish overall visual PASS.

## Bounded UBMA kernel

Use only for a load-bearing verdict:

- `RED` — strongest plausible error in the current visual conclusion.
- `GAP` — deciding evidence still missing.
- `UPDATE` — whether evidence changes the verdict.
- `GREEN` — what survives.
- `STOP` — whether any material contradiction remains.

Do not recursively audit the audit or run it for trivial differences.

## Failure and recovery

- Reference boundary unresolved → ask one decisive question or return `UNKNOWN`; stop.
- Critical detail unreadable → produce a tighter native crop; if still unreadable, `UNKNOWN`; do not guess.
- Generated brand text differs from canonical text → `FAIL`; hand off deterministic text finishing or regenerate only if that is the smallest viable fix.
- Asset output is a board/multiple panels → `FAIL`; issue one immutable asset-only brief.
- Measured aspect or native resolution fails → `FAIL`; do not hide the failure through cropping or upscaling.
- Render unavailable → `UNVERIFIED`; do not substitute source inspection.
- Required fix crosses scope → `EXPLICIT_RESCOPE_REQUIRED`; stop.
- Evidence conflicts → `UNKNOWN`; surface the conflict and stop.

## YAGNI and STOP

Default to zero persistent audit artifacts. Keep evidence in the active TASK or transient handoff unless an observed recurring failure justifies a durable artifact.

Do not create visual databases, standing ledgers, autonomous QA loops or another agent framework.

Stop when the bounded visual decision has been answered. If PASS survives and no material contradiction remains, do not continue suggesting polish. If correction is required, route only the minimum next action and stop.

## Compact output contract

```text
MODE: PRE_BUILD | ASSET_ACCEPTANCE | POST_BUILD
VISUAL ORACLE: PASS | FAIL | UNVERIFIED | UNKNOWN
PRE_BUILD READINESS: READY | NOT_READY | UNKNOWN        # PRE_BUILD only
ASSET ORACLE: PASS | FAIL | UNVERIFIED | UNKNOWN        # asset mode only
STRONGEST FALSIFIER: [one sentence]
DETAIL GATE: PASS | FAIL | UNVERIFIED | NOT_TRIGGERED
MATERIAL FINDINGS: [only acceptance-relevant findings]
HANDOFF: [minimum next action]
EVIDENCE:
- Reference: OBSERVED | MISSING
- Render/asset: OBSERVED | MISSING
- Critical crops: OBSERVED | MISSING | NOT_TRIGGERED
- Measured file gate: VERIFIED | UNVERIFIED | NOT_APPLICABLE
- Verdict status: VERIFIED | INFERRED | UNVERIFIED | UNKNOWN
STOP
```
