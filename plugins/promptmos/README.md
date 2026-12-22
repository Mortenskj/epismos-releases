# promptMOS 0.1.2

promptMOS turns a request into a clear prompt, keeps its requirements and source material, and stops there.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install promptmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add promptmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `promptmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./promptmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
