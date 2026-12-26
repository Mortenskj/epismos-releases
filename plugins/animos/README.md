# aniMOS 0.5.0

aniMOS builds and refines Three.js scenes, edits animation timing offline, and renders storyboard frames and MP4 video with sound.

The offline editor is `studio/aniMOS-Studio-Live-v0.1.html`. Rendering video needs Node 20.11 or later and a Chromium browser with WebCodecs; see [the video workflow](skills/animos/references/video.md). Three.js is bundled unmodified under its own MIT license (`LICENSE-three.txt` next to the files).

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install animos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add animos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `animos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./animos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
