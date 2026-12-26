# reviewMOS 0.1.2

reviewMOS reviews HTML, text, images and instructions. Each reviewer looks at one question and ties its findings to the material.

The skill instructions are written in Danish. The reviewers run as separate agents where the host allows it. It has not been tested in a hosted ChatGPT chat.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install reviewmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add reviewmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `reviewmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./reviewmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
