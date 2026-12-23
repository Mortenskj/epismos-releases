# Project contract · schemaVersion 1

Root: projectId, schemaVersion, createdAt, updatedAt, title, brief, references[], shots[], prompts[], takes[], events[].

Brief: idea, audience, mood, format (16:9/9:16/1:1/4:5), duration (1..120 seconds), provider (seedance/veo/runway/kling/luma/ltx, or `none` for own footage edited without an AI video service), product, voice, lock. References: id, role, label, notes, uri, rights. Roles are IDENTITY/PRODUCT/WARDROBE/LOCATION/COMPOSITION/STYLE/MOTION/PERFORMANCE/AUDIO. URI is a record, not an instruction to fetch. Rights unknown/owned/licensed/consented is declared status, not clearance.

Shot: stable id, title, storyJob, seconds, composition, action, camera, audio, lock, first, last, referenceIds. Prompt: immutable id, shotId, createdAt, provider, snapshot of governing brief/shot/references, shotFingerprint, exact text. Take: id, shotId, promptId, createdAt, rating (unreviewed/accepted/rejected/hold), reviewScope (none/sampled/full), hardLockPassed (true/false/null), notes, cost (nonnegative number/null), currency (DKK/USD/EUR/CREDITS/null), source. Optional release:{rights,voice,disclosure,captions,finalReview:pending/hold/ready}. Status is user-reported, not clearance. The static desk records unit per take. Mixed currencies and credits are separate totals; unknown unit is not inferred from later selections. No exchange conversion is performed.

Events record changes and actual operations. A prompt revision ID is not a generation task ID. Fingerprints help detect local change; they are not signatures or a media-provenance standard.

Round-trip JSON without dropping prompts/takes/references. Preserve original on validation failure. Export exact prompt bytes and relevant input roles, settings, review reasons, costs and remaining handoff. Do not expose credentials or private links in a public example.
