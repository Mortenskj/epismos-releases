# razorMOS 0.1.2

Simplify code and skill instructions while preserving required behaviour.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install razormos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add razormos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `razormos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./razormos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
