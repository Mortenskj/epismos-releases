# vidMOS · director method v0.1 · 2026-10-19

An original synthesis. References establish capabilities, not output guarantees.

## 1. Intention before generation
Write audience, desired response, distribution, running time, aspect ratio, tone, hard product facts and one dramatic change. Select a concrete story mechanism: reveal, contrast, observation, transformation or demonstration. A pretty clip without a job is not a completed brief.

## 2. Reference authority
Each input gets an immutable ID, version, hash where tools permit, permitted role, rights status and exclusions. Roles: IDENTITY, PRODUCT, WARDROBE, LOCATION, COMPOSITION, STYLE, MOTION, PERFORMANCE, AUDIO. A style reference never silently becomes a product reference. Conflicts return to the owner or stronger source; avoid averaging incompatible references.

## 3. Script and sound
Read the script aloud. Record or approve the performance first when exact words, comic timing, accent or pauses matter. Separate dialogue, ambience, foley and music. Specify speaker, language, exact line and permitted deviations. A silent hero loop can start from a visual beat instead. Audio-first is conditional, not mandatory for every film.

## 4. Continuity state
Freeze scene state: subject identity and wardrobe, object geometry/material/scale, positions and screen direction, eyeline/axis, hand occupancy, time/weather, light direction, action before/after, sound bed. Shot continuity is a graph of state changes, not a repeated list of adjectives. Explicitly identify intentional discontinuities.

## 5. Shot contract
Each shot: stable shot ID, story job, duration, framing, perspective/distance, lens character (not a hardware guarantee), one principal action, camera path and speed, first/last state, exact audio, reference roles, provider and mode, forbidden identity/product changes, deliverable and acceptance. Short fallback shots preserve intent if a complex take fails.

## 6. Provider compilation
Keep canonical intent independent of model syntax. Image-to-video: image owns appearance, prompt directs motion. Text-to-video: describe visible composition and action. Multimodal reference-to-video: bind each input to one authority. Performance transfer: reconcile source duration/pose and gesture mode. Multi-shot: check actual UI toggle and supported duration. Do not send a generic negative prompt field to an endpoint that does not support it.

## 7. Generate and select
Prepare first-frame still before spending on motion where it is useful. Change one causal dimension per iteration. Store failures with timestamp and reason. Compare actual full-resolution first/mid/last frames AND the entire motion/audio; contact sheets alone miss temporal failure. Check identity, product, physical contact, occlusion, screen direction, lip-sync, rhythm, sound and editability. Grade hard locks separately from taste. A hard-lock failure rejects the take even when beautiful.

## 8. Edit and finish
Build an animatic before final-resolution renders for multi-shot work. Preserve handles and room tone; use J/L cuts or cutaways when they serve the story. Add exact typography, logos, captions and disclosure deterministically in post. Separate picture, voice, music and SFX where available. Reframe intentionally for portrait rather than assuming center-crop. Verify actual encoded dimensions, frame rate, duration, audio channels, caption timing and destination requirements. Keep a clean master plus platform exports.

## Quality/cost boundary
Cost per accepted second = total generation + edit/voice/upscale expenditure divided by accepted usable seconds. Failed takes and unobserved costs remain in the log. Unknown cost is not zero. A documented reference feature does not prove geometric fidelity, and a nominal seed does not guarantee cross-version reproducibility.

## Evidence
- Runway image-to-video and text-to-video guides (opened): https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide ; https://help.runwayml.com/hc/en-us/articles/42460036199443-Text-to-Video-Prompting-Guide
- Performance capture distinctions (opened): https://help.runwayml.com/hc/en-us/articles/42311337895827-Performance-Capture-with-Act-Two
- Dialogue scene method (opened): https://help.runwayml.com/hc/en-us/articles/41748090660499-Creating-Multi-Character-Dialogues-with-Act-Two
- Voice conversion and language support (opened): https://elevenlabs.io/docs/overview/capabilities/voice-changer
- Editing/audio training (opened, training index only): https://www.blackmagicdesign.com/products/davinciresolve/training
- Veo direction controls (opened): https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1

Continuity graph, shot acceptance, cost metric and release workflow are vidMOS design decisions derived from the production problem. Their added value versus a plain prompt baseline has not been measured.
