# Cue sheet and freeze adapter contract

Original vidMOS implementations. The ideas of a cue sheet and a freeze introduction were inspired by guides from The Creator Stack; none of their text is included. They use the local renderer, not an assumed provider account. No network requests, package installation, speech model or generative calls.

## cue_sheet.py

```
python scripts/cue_sheet.py plan.json --output compiled.json
python scripts/cue_sheet.py plan.json --output reel.json --reels-source source.mp4 --width 360 --aspect 9:16
python scripts/reel_engine.py reel.json --output review.mp4
```

The source path in an emitted Reels manifest is relative to that manifest's directory. Inputs must already be available there. Do not move the manifest without updating/revalidating paths. The compiler does not read media: `source_duration`, words, events, source id and capability evidence are declarations. The Reels engine subsequently probes the actual media. A non-text effect cannot be emitted through the text-only bridge.

Top-level fields: `schema_version:1`, `kind` (speech/action/product/mixed), `fps` (supported exact integer or rational NTSC string), `source_duration`, `segments`, optional `words`, `events`, `cues`, `capabilities`, `safe_zone`, `exclusions`, `source` (provenance metadata). Unknown fields, duplicated JSON keys, non-finite numbers and boolean-as-number values are refused. Local limits: 2 MB JSON, 48 segments, 500 cues, 5,000 words, 1,000 events; these are not platform limits.

A segment has unique `id`, source `in`/`out`, and optional `speed`. Output duration is frame-quantized using half-up rounding. A cue has unique `id`, `anchor`, `duration`, known `effect`, `text` when needed, a meaningful `purpose`, optional normalized `box` and `claim_scope`.

Anchors:
- `{"kind":"word","id":"w0001","edge":"start"}` uses an actual supplied word. Words split by an edit are refused. Add `segment` when repeated source material makes the anchor ambiguous.
- `{"kind":"event","id":"peak","segment":"lift"}` uses a source event with a declared evidence note. It does not run detection/tracking.
- `{"kind":"beat","time":2.5,"evidence":"approved beat grid"}` or `kind:output` uses output time. An evidence string does not authenticate the beat.

Cues outside the edit, simultaneous overlapping cue rectangles and collisions with declared timed subject exclusions fail. Static rectangles are operator/model-declared: they are not face tracking. Read-time warnings are editable local heuristics, not automatic creative rejection or a platform rule. Layout/font metrics still need the actual renderer. Cue start is the animation-envelope start, not guaranteed first/full text visibility. The retained minimal/caption renderer has a 100 ms entry fade and 140 ms exit fade; an instantaneous or peak-on-beat effect requires an appropriate animation backend and a measured envelope. In the rendered test, a frame-57 cue first exceeded the visible-pixel threshold at frame 58.

`normalize_words()` imports `words` or Whisper-style `segments[].words`; it refuses to fabricate word timestamps from segment-only captions. No ASR is included. The caller must review names and timing against actual source audio.

Capabilities have `{available: boolean, evidence: string}`. Missing effect dependencies yield `BLOCKED_DEPENDENCY`; declared dependencies yield `REQUIRES_BACKEND_EXECUTION`, never 'rendered'. Only captions/titles can be handed to the existing local text renderer. Inverse alpha is not accepted as `clean_plate`. Generated inserts are refused for `claim_scope:documentary_proof`.

## freeze_release.py

```
python scripts/freeze_release.py PROJECT --source source.mp4 --frame 30 --hold 1.5
python scripts/freeze_release.py PROJECT --source source.mp4 --frame 30 --hold 1.5 --card approved-card.png --approve-card --render result.mp4
```

`PROJECT` must exist; media paths are local relative files below it. The adapter imports the existing adjacent `reel_engine.py`. It checks displayed geometry, exact supported fps, actual frame timestamps, colour and bounded work, then writes an exclusive manifest and receipt. No silent HDR conversion, stretching, overwriting of accepted output or remote asset fetching.

At source frame F, the edit plays `[0,F)`, inserts H held/card frames, and resumes at source frame F. No source frames are intentionally removed. Original audio is silenced in the added hold and resumes at F/fps; only measured tests establish behavior. With no card, a real source frame is extracted. With a card, the supplied image must match upright dimensions and be explicitly approved. Neither case creates a matte or verifies the visual truth of the card.

Only the existing engine's four aspect ratios and supported exact rates are accepted. A 60-second source limit and engine pixel-work cap bound this adapter. At least 0.14 seconds of source must remain on each side; hold is 0.2..10 seconds. These are implementation limits, not universal editorial rules. VFR/discontinuous inputs require an explicit normalized copy. H.264/AAC re-encoding is not lossless/source-quality parity.

## Evidence boundary

Cue tests cover timing arithmetic, malformed inputs, ambiguous replays, false dependencies and protected layout. Actual short synthetic renders cover the bridge and freeze/release frame/audio behavior. They do not prove Whisper accuracy, full portrait matting, Three.js or HyperFrames operation, artistic quality, mobile playback or native plugin selection.
