# petMOS 0.2.1

petMOS creates and animates a character from its brief or existing artwork, and delivers real frames, a playable preview and a ZIP.

It is written for ChatGPT with an image tool. The local scripts need Python 3.10 or later and Pillow. They cut, register and assemble pictures you already have; they do not draw. They cannot judge whether an animation looks good, so look at the preview yourself.

ChatGPT's own registered pets are not covered.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install petmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add petmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `petmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./petmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
