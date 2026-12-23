# Frame-seeked camera and typography lane · candidate 0.1

Use for explicit source-bound digital camera paths and measured text animation when installed Python Playwright, Chromium, Pillow, FFmpeg and ffprobe are actually available. This is an original, bounded vidMOS implementation, **not installed HyperFrames, Remotion, After Effects or Fusion**. It does not install dependencies, make network calls or run arbitrary project HTML/JS.

```sh
python scripts/motion_scene.py scene.json --validate-only
python scripts/motion_scene.py scene.json --output review.mp4
```

The script uses `chromium` or `google-chrome` from PATH, then the browser Playwright installed. Give another Chromium or Chrome with `--chromium PATH`.

## Input
`schema_version:1`, local relative `source`, source `start` seconds, `duration` 0.2..12 seconds, exact `fps`, even output `size:[width,height]`, a concrete `purpose`, and `camera` with 2..24 ordered keys spanning time zero to duration. Each key has `time`, normalized upright-source `rect:[x,y,width,height]`, and incoming `ease` (`smooth` quintic, `linear`, or `ease-out`). All supported easing stays within the endpoint rectangles. Frame state is calculated from frame index/FPS, independent of real-time playback and seek order.

Rate changes require `normalize_fps:true`; this resamples to the declared rate without optical interpolation. Source-rate equality alone is not a complete VFR inspection. Output frames are quantized half-up. Known HDR/wide-gamut and non-square-pixel inputs are refused pending proper normalization. The chosen crop must match output aspect; more than 1.5x crop enlargement requires `allow_upscale:true`. That is a local guard, not a guarantee of sharpness. Rotation metadata is honored before crop interpretation.

`titles` have unique `id`, exact `text`, `start/end`, output-normalized `box`, pixel `font_size`, optional `weight`, hex `color`, `animation` (`none/fade/reveal/slide`), `enter/exit` seconds, and `purpose`. Simultaneous declared boxes cannot intersect. Browser font/layout measurements reject actual overflowing text; they do not authenticate facts or prove reading comfort. `protected` adds timed output rectangles with a `reason`; these are explicitly supplied exclusions, not face detection. `shade:0..1` optionally applies a fixed top/bottom scrim, default **0**. No implicit grade or luxury palette.

`audio.mode` is `source`, `mute`, or `file`. Source mode preserves the selected recording interval at the declared gain; file mode needs an existing relative file and explicit offset/gain. No soundtrack is invented. AAC encoding is not byte-identical to the input. A missing source audio stream results in silent video. A separate file is not inferred to have commercial rights.

## Execution and boundaries
The renderer extracts the smallest integer source rectangle containing the camera path, without proxy scaling. It maps all camera rectangles into that lossless extraction region. PNG source samples feed an owned in-memory browser page; fonts and every image load are awaited. Lossless browser PNG captures feed one H.264 encode. The current host uses Chromium's fast PNG capture option after pixel-parity checks; there is no wall-clock screen recording.

No subject tracking, matting, new coverage, masks, motion blur, optical flow, arbitrary transitions, 3D or advanced colour finishing is implemented by this lane. Use the existing scene-compositor pilot only within its documented supervised limits, or an observed capable specialist backend. Do not silently downgrade unsupported effects.

A local 720-frame and 600-second execution budget bounds this candidate. Actual timeout/failed render is a failure, not a delivery. Temporary lossless frames can be large. Output and receipt paths must be new; accepted films are not overwritten. Receipt binds source, project and output hashes, frame count/rate, dimensions, browser version and sampled layout. Full decode is executed. Creative acceptance, audio listening, recipient playback and flash-safety certification remain separate.

## Timing authority
For action-led edits, use inspected action cues; for speech use reviewed word timings. The existing cue compiler can calculate their output frames. This renderer accepts the resulting explicit times; it does not find or verify the event itself. A mathematically smooth zoom timed to the wrong moment is still a bad edit.

See `creative-acceptance.md` in the Director references. Tests and short pilots are implementation evidence, not a commercial-quality benchmark.
