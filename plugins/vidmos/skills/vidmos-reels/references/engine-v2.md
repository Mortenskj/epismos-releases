# Local engine v2 contract

`python scripts/reel_engine.py project.json --output unique.mp4`  
`--validate-only` checks manifest and media metadata; `--fast-test` chooses a draft final encode. No network/upload or publishing. FFmpeg/ffprobe required; Pillow/font discovery required for cues. Read the actual implementation for exact bounds. This is not an NLE interchange schema.

## Compatibility
Schema1 keeps the previous default look; schema2 defaults to neutral. Supported aspects: 9:16(default),16:9,1:1,4:5. Width must yield exact even dimensions: e.g360portrait,640landscape,360square,360for4:5. Supported FPS: integers24/25/30/50/60 or exact NTSC strings24000/1001,30000/1001,60000/1001. A floating29.97 is rejected rather than rounded. Durations quantize to output frames; requested and intended durations are both recorded.

## Segments
Source is a local relative path below the manifest folder, never a URL. `in` is source seconds; `duration` is output seconds; `speed` multiplies source progression. `focus` is normalized overflow alignment, not a detected face. `motion`:static,push,pull,pan-left,pan-right. Digital reframing does not add true camera parallax.

`crop:[x,y,w,h]` uses normalized upright-source coordinates. `fit:contain` preserves the cropped image with padding; `cover` fills output and can discard edges. `protected_regions` is a list of normalized upright-source rectangles which must remain visible for static edits. The caller must cover subject movement over time. The engine refuses to certify moving protected crops; tracking is not implemented. Source metadata cannot prove perceptual fidelity.

## Text
Each schema2 title/caption needs `start,end,text,style,box`. The box is normalized output space. Styles:minimal,impact,caption. `font_size` is a nominal1080-width size, not an absolute pixel value at all resolutions. Font metrics wrap/fit at a minimum; actual rendered review remains required. `safe_zone` is an explicit output rectangle, not a claimed platform standard. `overlay_exclusions` contains timed protected output boxes. Simultaneous overlapping text boxes and text/protected-area collisions are rejected.

Exact logos and advanced multi-layer graphics require a separate capable compositor; plain text is not a substitute. Font files are runtime inputs only and are not distributed with this package.

## Audio and colour
`keep_source_audio` is explicit. Schema2 source gain defaults1. Music/voice are separate local paths. `music_offset` selects a source start; `voice_delay` places speech on the timeline. `music_loop` is false by default in schema2; schema1 keeps its legacy loop behavior. `duck_music` requires music and voice. `normalize_audio` is false by default in schema2. If enabled, `target_lufs` is a local finishing choice, not an Instagram rule. Always inspect measured output and listen before approval.

Identified HDR/wide-gamut footage requires a verified managed transform before this local SDR path. Untagged sources remain assumed SDR. No automatic camera-log detection or tone mapping is claimed. Neutral means no stylistic grade; it is not calibrated colour.

## Export and evidence
Lossless FFV1/PCM intermediates feed one final H.264/AAC encode. This costs more temporary disk. Frame count, rate, dimensions, AV duration alignment, full decoding and encoded audio loudness/true peak are checked. Silent/ungated loudness is null, not a fabricated zero. Final creative, identity, rights, platform and recipient checks remain separate.

Use `delivery_pack.py video.mp4 video.receipt.json delivery.zip --manifest project.json` to package explicit outputs. It does not prove that a recipient can open the archive and does not upload anywhere. Never overwrite a prior accepted film to obtain a retry.

## Safety bounds
JSON is limited to2 MB and rejects duplicate keys/non-finite constants. A local six-billion output-pixel-frame budget and free-space estimate guard this simple renderer; these are local operational limits, not Instagram specifications. Output is published only after QA via exclusive same-filesystem links. This path was tested on Linux; Windows filesystems/permissions remain untested. Media codecs still run in FFmpeg and require an appropriately sandboxed host. The input manifest is not permission to execute arbitrary code.

## Compatibility notes from final regressions
Non-square sample aspect ratios are refused pending normalization, not silently stretched. Measured text line breaks remain authoritative through ASS compilation. Unknown rights may be declared for a private draft in the production contract; that does not satisfy the separate final release gate. Example-v2.json is an illustrative manifest with a placeholder local asset, not an already rendered project.
