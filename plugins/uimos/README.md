# uiMOS 0.2.1

uiMOS turns user intent into a working web or app interface: visual design, layout, accessibility, interaction states and checks of the result.

It builds on a research snapshot from 21 October 2026 and rechecks facts that change. The optional helper needs Python 3.9 or later. Files named under "Optional additions" are not part of this package.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install uimos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add uimos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `uimos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./uimos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
