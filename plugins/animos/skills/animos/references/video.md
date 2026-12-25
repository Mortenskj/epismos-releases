# Render a video: time-driven scenes to MP4

For a linear piece the viewer watches rather than operates, such as an explainer, an intro, or a
social clip. Every frame is drawn by three.js code, so a change is an edit followed by a re-render,
which takes seconds rather than a new generation. Keep it that way. It is the reason the result is
consistent and cheap to iterate. For an interactive viewer, use the other entry points instead.

If a real animal, person, product or vehicle in the film must look real, approve its grey shape through
[lifelike models](lifelike.md) before you animate it.

## Set up the studio

```sh
python3 scripts/start-scene.py <new-project-path> --example video   # from this skill's directory
cd <new-project-path> && npm ci
```

The copy contains `render.mjs`, `audio.js`, `say.ps1`, the check tools `frames.mjs`, `motion.mjs`, `shot.mjs` and
`ab.mjs`, `capture.mjs` for HTML pages, the reference scene `index.html` and an example project. Its
README lists the commands. Set `ANIMOS_BROWSER_EXECUTABLE` to the absolute path of a custom
Chrome or Chromium installation if needed. One folder per animation:
`projects/<slug>/<slug>.html`, with output in `projects/<slug>/out/`.

```sh
node render.mjs projects/<slug>/<slug>.html --storyboard           # stills at BEATS + <slug>-storyboard.png, 960×540
node render.mjs projects/<slug>/<slug>.html --storyboard 0,2.5,7   # stills at chosen times
node render.mjs projects/<slug>/<slug>.html --draft                # <slug>-draft.mp4, 960×540
node render.mjs projects/<slug>/<slug>.html                        # <slug>.mp4, 1920×1080
node render.mjs projects/<slug>/<slug>.html --size 1080x1920       # a vertical reel (draft and storyboard: 540×960)
node render.mjs projects/<slug>/<slug>.html --query "pt=16" --suffix pt   # page parameters; writes <slug>-pt.mp4
node frames.mjs projects/<slug>/out/<slug>.mp4 sheet.png 1,4.2,9   # check the file: tracks, frames at t, sound onsets
node motion.mjs projects/<slug>/out/<slug>.mp4 --strips projects/<slug>/out/motion   # every frame: holds, jumps, duplicates, flashes, cuts
node motion.mjs <video.mp4> --accept projects/<slug>/accepted.json                     # findings a person has looked at and accepted pass
node shot.mjs "projects/<slug>/<slug>.html?pt=16" 4.2 shot.png     # one frame, timed including the GPU
node ab.mjs a.html b.html ab.png 1.2,4.2 [--crop x,y,w,h]          # the same moments side by side
node determinism.mjs projects/<slug>/<slug>.html                   # same t, same frame (exit 1 names the times)
node readcheck.mjs projects/<slug>/<slug>.html                     # text held long enough, inside the safe area
```

Treat exit code 1 as a failed render even if a file was written: it means the page threw an error.

## The scene contract

The renderer drives time itself, frame by frame and faster than real time. `index.html` shows every
point below.

- `window.DURATION` is the length in seconds. `window.seek(t)` positions everything for time `t` and
  calls `renderer.render`. A scene may also draw on a 2D canvas (pixel art, a doodle) instead of WebGL;
  the renderer encodes whatever the page's first canvas shows. `seek` may be `async`: the renderer waits for it before taking the frame, which
  a path tracer needs while its shader compiles. Without an `await` inside, it still draws at once.
- `window.BEATS = [{ t, label }]` lists the storyboard moments, with a short label each.
- `window.SOUNDS = [{ t, sfx | src, gain }]` is optional. Without it the MP4 is silent.
- `window.TEXTS(t)` is optional and returns `[{ id, text, x0, y0, x1, y1 }]`: every text the viewer should read at
  `t` and its box in CSS pixels. `readcheck.mjs` uses it; `index.html` shows how to project a text plane's corners.
- Everything visible is a pure function of `t`. Do not use `Math.random()` (use a seeded PRNG), and
  do not use `Date`, `performance.now()`, accumulated physics or tweens that carry state between
  frames. Frames are rendered out of order and the storyboard jumps straight to a time, so carried
  state makes the storyboard and the video disagree. `node determinism.mjs <page>` checks this: it draws each beat
  and 10%, 50% and 90% of the length in order, after a jump to the far end, and each as the first seek of a fresh
  page load, and exits 1 if any frame differs. Run it on the raster mode: a path-traced frame is not repeatable unless the tracer is seeded.
- **Physics** is allowed when it is baked: simulate once at a fixed step (for example 1/240 s) from 0 to `DURATION`
  before assigning `seek`, keep the states in an array, and let `seek(t)` interpolate between the two nearest
  states. A physics engine such as Rapier steps at a fixed rate by default; a varying step breaks repeatability.
- **Hand-drawn, painted, filtered 2D or tweened looks:** [the resource atlas](resource-atlas.md#2d-looks-and-sound-effects-for-time-driven-video)
  lists libraries tested against this contract, with the setting each needs to repeat.
- Assign `window.seek` last, after everything asynchronous has loaded (fonts, textures, voice
  takes). The renderer starts the moment `seek` exists.
- `?render` in the URL means: no animation loop, `preserveDrawingBuffer: true`, pixel ratio 1.
- Keep assets local. The importmap points at `/node_modules/…` with a leading slash so it resolves
  from any project folder. Keep all on-screen text in one `TEXT` object, so wording changes never
  touch animation code.

## Sound and voiceover

Sound is mixed offline at 48 kHz stereo with a peak limiter. The encoder requests 192 kbps
and chooses AAC when the browser supports it, otherwise Opus. The storyboard is silent.

- **Effects** are synthesized in `audio.js` and sound the same every render (samples differ by
  float rounding only): `whoosh` (0.7 s, camera moves), `pop` (something appears), `chime` (a
  message lands), `thud` (arrival or impact), `tick` (small steps) and `riser` (builds for 1.2 s
  into a reveal). `gain: 0` mutes one.
- **Files** such as music or recorded effects go in the project folder:
  `{ t: 0, src: 'music.mp3', gain: 0.25 }`. Use only material the user has the rights to, and do
  not fetch music or effects from the web unasked.
- **Voiceover** is one file per line, `voice/01.wav`, `voice/02.wav` and so on. On Windows,
  `pwsh -NoProfile -File say.ps1 -LinesFile projects/<slug>/voice.txt -Out projects/<slug>/voice`
  makes a free, synthetic Danish scratch voice ("Microsoft Helle") that is good enough to time a
  draft. Use a fresh output directory when generating scratch takes. The helper refuses to
  overwrite numbered recordings. Replace a WAV with your own WAV under the same name. To use an
  MP3 or M4A instead, also change its filename in the scene's voice file list.
- **Timing follows the voice.** `const voice = await voiceTimeline(files, { gap })` reads the
  durations and returns `starts`, `ends`, `duration` and `sounds`. Derive every beat, camera key and
  effect from `starts` and `ends`, and use `voice.duration` as `DURATION`. A new recording then
  re-times the whole video with no code change. `projects/fra-prompt-til-video` shows the pattern.
- **Put movement and effects in the pauses.** `gap` is the pause after each line, given as one
  number or a list. Use about 1 s where the camera moves, and start a whoosh at `ends[i]`. An effect
  under speech was measured as masked in the reference test.
- Keep effects at about 0.3–0.5 gain against voice at 1.0, with at most one effect per visual event.
- **Cutting to music.** `python beatgrid.py music.mp3 projects/<slug>/beats.json --bpm-hint 128` (needs
  `pip install librosa soundfile`) writes `bpm`, `t0`, `period` and `beats`. Load the JSON before assigning `seek`
  and put cuts and hits on `beats[i]`. Check two things before building on it: the printed fit residual (above about
  15 ms the tempo changes, so fit each section separately) and the tempo itself, because librosa often reports half
  or double the true tempo; `--bpm-hint` corrects that. It stops with an error below 4 detected beats. On synthetic drum tracks the grid stayed within 7 ms over
  72 s, while a grid built from librosa's tempo number alone drifted up to 300 ms. Real music was not tested.
- **Recorded effects you cannot hear** can still be chosen by measurement: attack time, the time to
  fall 20 dB, and brightness (zero crossings). A heavy metal object on concrete measured as a 10 ms
  attack, about 110 ms to -20 dB and 1.3–1.5 kHz; 4–8 kHz files read as thin. Most files start with a
  few tens of milliseconds of silence: place them that much earlier, and confirm with `frames.mjs`
  that the onsets land on the contact frames. Report that the sound was measured, not heard.

## Workflow

1. **Brief.** Get the topic, the audience, where it will be posted, the length, and whether it needs
   a voiceover. Defaults: 15–30 s, 16:9, the user's language, sound effects on, no voiceover.
   On-screen facts come from the user or a checked source. A video looks authoritative and gets
   shared.
2. **Theme.** Propose one theme in 3–4 lines: the metaphor, the palette, materials and light, the
   camera, the typography, and why it fits. Add a one-line alternative. Carry on with the proposal;
   the storyboard is where the user judges it. Apply [scene direction](direction.md) to lighting
   and materials.
3. **Beats.** Write 4–8 beats with a time, what is on screen and the text, one idea per beat. With a
   voiceover, write `voice.txt` now and generate the takes before building.
4. **Build** `projects/<slug>/<slug>.html` from `index.html`.
5. **Storyboard.** Render it and inspect the sheet before the user sees it. Check that text is
   legible and inside the frame, that nothing important is cut off or hidden, and that the beats
   read as a story. Run `determinism.mjs`, and `readcheck.mjs` when the scene has `TEXTS`. Fix and re-render, then deliver the sheet with the beat list. Iterate with
   storyboard renders until the user approves.
6. **Draft MP4.** Motion, timing and sound are judged here. You cannot listen: report the printed
   sound count and peak, and run `frames.mjs` on the file. It lists the sound onsets it finds, so
   compare them with each sound's `t`. Say that the sound was measured, not heard. Run `motion.mjs` on
   the file as well (see [Motion check](#motion-check)) and look at the strip of every finding.
7. **Final MP4** at 1920×1080 after approval. Check it with `frames.mjs` and `motion.mjs`: the frames they
   decode carry their own timestamps. Do not draw a `<video>` after `seeked` to check a frame: `seeked` means the
   seek finished, not that the new frame can be read, and it returned a stale frame in testing.
   Report the length, size, codec, render time and what you did not check.

## Craft

- Hold text for at least 1.5 s plus about 0.3 s per word. Make titles at least 5% of the frame
  height. Keep text inside the central 90% of the frame, and check that special characters (æ, ø,
  å) render.
- Use easeOutCubic for entrances and easeInOutCubic for camera moves. Nothing should be linear
  except a constant spin. Stagger related entrances by 0.1–0.2 s.
- Use slow, continuous camera moves, at most one per beat. Light with one shadowed key and a soft
  fill, and add fog where a floor edge would show. Use one background and one or two accents.
- Hold the final frame for 0.5–1 s.
- **Limited animation** (stop-motion, "on twos", 12 fps, boiling lines) is a rule for time, not a lower
  frame rate: keep rendering at 30 fps and pose the scene at a held time,
  `const held = (t, fps) => Math.floor(t * fps + 1e-6) / fps`, for example `pose(held(t, 15))` for twos.
  For clay or doodles that "boil", seed the per-frame jitter with `held(t, fps)`, so a held drawing stays
  identical and the next one differs. Let the camera keep moving smoothly on top, or the shot reads as a
  frozen video rather than stop-motion.
- Draw text on a `CanvasTexture`, as `index.html` does. A custom font file goes in the project and
  is awaited with `FontFace` before `seek` is assigned.
- **Put depth on points, not on control points.** A logo path made of cubic Béziers stays smooth only
  while its control points stay in line. Adding a depth function (`z = f(x, y)`) to the control
  points broke that in 3D: up to 15° kinks at the joins, which showed as rings across a metal tube.
  Build the path flat and add `z` to the points the curve returns (a small `THREE.Curve` subclass).

## Motion check

A storyboard, a frame sheet or a reviewer looking at stills cannot see a picture that stands still for three frames
or a zoom that moves in jumps, yet a viewer sees both at once as stutter. `motion.mjs` decodes every frame of
an MP4 at 640×360 and compares each with the one before. It works on any MP4, including edited or generated
footage, not only on renders from this studio.

- **hold:** a picture shown 3 or more frames inside a move, as when a 24 fps clip plays at half speed.
- **stepped:** a picture that changes only in jumps, at least 4 in a row, 2–12 frames apart, as when a still
  is zoomed in whole pixels.
- **stutter:** more than 30 % repeated frames around a moment, with no longer hold to explain them.
- **hitch:** a single duplicated frame in otherwise smooth motion.
- **flash:** one frame brighter or darker than both of its neighbours.
- **flicker:** brightness that alternates for 4 or more frames.
- **pop:** one frame of another picture.

These pass: still shots, cuts, fades, animation on twos, and the regular one-in-five repeat of a 24 fps
clip shown at 30 fps. Limited animation on threes or slower, without a camera move on top, is reported as
**stepped**. Judge whether that is intended.

**Cuts.** The tool also finds hard cuts: a frame that changes 3 times more than any frame within 4 on either side
of it. It lists them as `cuts` and names each finding within 6 frames of one as next to that cut. When several
findings sit next to cuts, the cause is usually in the edit: a shot shorter than its slot, padded with its last frame.
Fix that once where the film is cut together, not finding by finding.

**Accepted findings.** Someone who has looked at a finding and judged it acceptable records it in a JSON list, with a
reason. The list is passed with `--accept`:

```json
[{ "kind": "hold", "t": 12.4, "reason": "Intended pause on the logo; watched at full speed by <name> on <date>." }]
```

A finding of the same kind within 0.1 s of `t` is then marked accepted and no longer fails. An entry that matches
nothing is reported as no longer found, so the list does not outlive the film it was written for. An entry without
a reason is refused. Only a person who watched the moment accepts it; the tool and its reviewers do not.

`--strips <dir>` writes the frames around each open finding with the flagged ones marked. The tool counts
pixels; it does not judge whether a finding is visible. Exit codes: 0 means nothing open (nothing found, or all
accepted), 1 means open findings, and 2 means the file or the accepted list could not be read. The last line is
JSON.

On 2026-12-01 it was run on three copies of a real 60 s 1080p film, about 28 s each on an RTX 2080 SUPER.
- The copy before a stutter fix showed both faults the viewer had reported: holds in a half-speed clip at
  28–32.5 s, and a whole-pixel end-card zoom that jumped every 3–9 frames.
- The fixed copy was clean at both places.
- The final copy still showed six findings. Two are 4-frame holds where a clip's last frame was cloned to
  fill time. Two are duplicated frames in a time-lapse, which changed 0.0 % against the 33–41 % of their
  neighbours. Whether a viewer notices these was not tested.
- In the final copy it found 10 cuts. FFmpeg's `scdet` (threshold 10) found 8 of them; the other two (16.9 s and
  44.4 s) were checked by eye and are hard cuts it scored at 7.7 and 9.0. Three of the six findings sit next to a cut.
- FFmpeg's `siti` filter (ITU-T P.910 temporal information) confirmed the four holds and duplicates independently.
  It could not decide the two findings inside slow motion.

## HTML pages that cannot be seeked

`capture.mjs` makes a deterministic MP4 from a page that has no `seek`, such as an exported
conductMOS presentation:

```sh
node capture.mjs talk.html out/talk.mp4 --seconds 10 --fps 30 --cues 3:next,6.5:next --stage ".audience .stage"
```

At each cue it presses Next (ArrowRight). For every frame it pauses all CSS and Web Animations in every
frame of the page, iframes included, and sets each to the video time since that frame was created. It
then screenshots the stage at 1920×1080 and encodes in the browser. It is slow, about 170 s for 10 s
of video, and adds no sound. If scripts move the page (`requestAnimationFrame`, `setTimeout`, GSAP or Anime.js on
HTML), add `--clock`: it stops the page's clock and advances it frame by frame. Without it that motion runs in real time
and lands wrong. On a 3 s GSAP page the captured frames were identical in two runs. It does not cover `<video>`, motion
computed in a worker or unseeded `Math.random`, and a page that needs a timer before its stage appears times out. A page that
rebuilds its iframes on each step restarts their animations, and the capture shows that faithfully:
conductMOS did so until 0.3.1.

## Path tracing (optional, slow)

`three-gpu-pathtracer` (MIT) gives real reflections, soft shadows and light bouncing between surfaces.
Install it next to `three-mesh-bvh` and switch it on with a page parameter, so the raster render stays
the fast default. Measured on an RTX 2080 SUPER at 1080p: about 0.14 s per sample. 4 motion-blur
subframes of 16 samples took 47 minutes for 10 s, and the grainy result was 81 MB against 4.2 MB
for raster. Version 0.0.28 had six traps, each found the hard way:

- Its shader compiles asynchronously and samples are skipped meanwhile: make `seek` async and wait
  while `isCompiling`.
- `setScene` only queues the reset, so `samples` still shows the last frame's count. Call
  `renderSample()` once before trusting it, or every frame after the first is a copy.
- WebGL calls only queue GPU work. Time a frame with a 1-pixel readback (`shot.mjs` does).
- When geometry changes it refits the old BVH instead of rebuilding it. A tube that grows made the GPU
  hang until Windows reset it (DXGI "device hung"). Clearing the generator's cache forces a rebuild;
  that is a private field (`_generator.staticGeometryGenerator._intermediateGeometry`), so pin the version.
- It ignores `drawRange`, does not see changed morph weights, and copies 3-channel vertex colours as 0
  (use RGBA). It keeps textures in 8 bit, so a dark gradient bands; use vertex colours instead.
- It has no fog and no `envMapIntensity`: a dark floor turned grey from Fresnel reflection of the HDRI.
  A `specularIntensityMap` that fades with distance removed the horizon line.

Fireflies (bright specks along metal edges) were still visible at 48 samples. Fewer bounces and a
stronger glossy filter made no visible difference. A clamp to a few times the neighbours' mean was
added afterwards; its effect was not measured on its own.

## Limits

- Tested on Windows 11 with Google Chrome and an NVIDIA GPU (2026-11-13). There, the 6 s reference
  scene rendered at 1080p in 1.5 s, and a 34.7 s scene with 20 sounds rendered as a draft in 2.3 s.
  On Linux, Chromium 153 with SwiftShader rendered the 6 s reference draft at 960×540, 30 fps
  with H.264 and Opus. Playwright's own Chromium may render in software and may lack H.264,
  in which case the renderer writes VP9 or AV1 in MP4 and warns.
- Any frame size with both sides divisible by 4 renders (`--size`); 16:9 and 9:16 are tested. A scene
  must size its camera and canvas from `innerWidth`/`innerHeight`, as `index.html` does, and keep text
  inside the frame at the chosen aspect. Timing follows whole voice lines, not words, because there is
  no speech recognition.
- `say.ps1` is Windows-only. Nobody has listened to how the scratch voice pronounces English words.
  Whether a video is published with the synthetic voice is the user's decision. They can record
  their own takes instead.
- No music is bundled. Rendered files have been played back in Chrome's own player only.
- `python -m http.server` does not answer range requests, so Chrome cannot seek far into an MP4
  served from it. To inspect a frame, load the file as a blob or open it from disk. `frames.mjs` hands
  the file to the page as a local file: an 81 MB body sent through Playwright's request route closed
  the page.
