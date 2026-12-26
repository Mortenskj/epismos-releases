# expertMOS 0.2.3

expertMOS looks at a task the way an experienced practitioner would, and applies the resulting decisions with the relevant specialist.

It can hand work to other MOS plugins if you have them installed. It also works alone.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install expertmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add expertmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `expertmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./expertmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
