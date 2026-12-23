# plugMOS 0.3.0

plugMOS finds the smallest skill, agent plugin or MCP integration that solves a concrete task, and says which layer was actually tested.

The skill instructions are written in Danish. skillMOS already includes plugMOS as a module, so you only need one of them.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install plugmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add plugmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `plugmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./plugmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
