# aniMOS video studio

Time-driven three.js scenes, rendered frame by frame to a storyboard sheet and to MP4 with sound.
Every frame is drawn by the scene's code; no image or video model is involved, so a change is an
edit and a re-render that takes seconds.

## Set up

From this directory, with Node 20.11 or newer and Google Chrome installed:

```sh
npm ci
```

This installs three 0.187.0 (the same revision as the Atelier and Studio), mediabunny (MP4 and
audio encoding in the browser) and playwright-core (drives the installed Chrome; it downloads no
browser). No ffmpeg is needed. If your Chromium is installed outside Playwright's standard
locations, set `ANIMOS_BROWSER_EXECUTABLE` to its absolute executable path. The renderer uses that
path first. Otherwise it tries the `ANIMOS_BROWSER_CHANNEL` channel (Chrome by default), then
Playwright's installed Chromium.

## Render

```sh
node render.mjs --storyboard                                  # index.html: stills at BEATS + storyboard sheet, 960×540
node render.mjs --draft                                       # index-draft.mp4, 960×540
node render.mjs                                               # index.mp4, 1920×1080
node render.mjs projects/<slug>/<slug>.html --storyboard      # a project scene; output in projects/<slug>/out/
node render.mjs <page> --size 1080x1920                       # vertical reel; draft and storyboard are half size
node render.mjs <page> --query "pt=16" --suffix pt            # page parameters; the file is named <slug>-pt.mp4
```

Check what was made:

```sh
node frames.mjs <video.mp4> <sheet.png> 1,4.2,9              # tracks, frames decoded at those times, sound onsets
node motion.mjs <video.mp4> [--strips <dir>] [--accept <f>]   # every frame: held pictures, jumps, duplicates, flashes, flicker, cuts
node shot.mjs <page[?query]> 4.2 <shot.png>                   # one 1920×1080 frame, timed including the GPU
node ab.mjs <pageA> <pageB> <ab.png> 1.2,4.2 [--crop x,y,w,h] # the same moments side by side, plus a full-size crop
node capture.mjs <page.html> <out.mp4> --seconds 10 --cues 3:next   # MP4 from an HTML page without seek; add --clock if scripts move it
node determinism.mjs <page[?query]>                              # same t, same frame: in order, after a jump, each in a fresh page
node readcheck.mjs <page[?query]>                                # every text in TEXTS(t) on screen long enough to read
python beatgrid.py music.mp3 beats.json [--bpm-hint 128]         # optional: beat grid from a music file (needs librosa)
```

The script prints the GPU, codec, render time, sound count and peak level, and exits with 1 when
the page threw an error. To view a scene live, serve this directory (`python -m http.server 4174`)
and open `/index.html` or `/projects/<slug>/<slug>.html`. Add `?t=4` to freeze it at 4 s.

## Files

| File | What it is |
|---|---|
| `index.html` | Reference scene. Copy it to start `projects/<slug>/<slug>.html` |
| `render.mjs` | Renders a scene to a storyboard or MP4 |
| `browser.mjs` | Starts the browser for every script here: Chrome, else Playwright's Chromium |
| `frames.mjs` | Checks an MP4 from the file: tracks, decoded frames, sound onsets |
| `motion.mjs` | Checks the motion of an MP4 frame by frame: holds, stepped zooms, duplicates, flashes, flicker; finds cuts and the findings next to them; takes a list of accepted findings. Idea from Abyssal Garden's brief (MIT) |
| `shot.mjs`, `ab.mjs` | One timed frame; the same moments of two versions side by side |
| `capture.mjs` | MP4 from an HTML page that has no `seek`, such as a conductMOS presentation |
| `determinism.mjs` | Checks that every frame is a function of `t` only. Idea from pixelfx (MIT) |
| `readcheck.mjs` | Checks reading time and safe area for the texts a scene lists in `TEXTS(t)`. Mechanism from lemo-opuscar (MIT) |
| `beatgrid.py` | Optional Python helper: a beat grid from a music file with librosa. Method from video-shotcraft (Apache-2.0) |
| `audio.js` | Synthesized effects, sound files, voice timing and the offline mix |
| `say.ps1` | Windows only: Danish scratch voiceover from `voice.txt` with "Microsoft Helle" |
| `projects/fra-prompt-til-video/` | Example whose timing follows its voiceover. Run `say.ps1` in a fresh `voice/` folder to make the takes |

The scene contract, workflow, sound and craft notes are in the installed aniMOS skill's `references/video.md`.
