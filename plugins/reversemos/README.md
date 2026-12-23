# reverseMOS 0.1.2

reverseMOS adapts existing software or a workflow into something you can use, by integration, extension, source reuse or reconstruction.

REA, a separate analysis connection, is optional and not included. Use it only on software you have the right to work with.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install reversemos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add reversemos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `reversemos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./reversemos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
