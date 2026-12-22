# conductMOS 0.3.4

conductMOS creates editable presentations with portable HTML, speaker notes, reveal steps and custom sandboxed HTML graphics.

Live Studio, for editing a presentation together with an assistant on your own computer, needs Python 3.10 or later. See [Live Studio](LIVE-STUDIO.md). The tests named there are not part of this package.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install conductmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add conductmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `conductmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./conductmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
