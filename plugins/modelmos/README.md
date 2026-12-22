# modelMOS 0.1.12

modelMOS recommends a model and reasoning effort for a task, and delegates only where the host offers its own agent controls.

It gives instructions and a few offline scripts. It does not call model APIs. Savings have not been measured. See [provenance](PROVENANCE.md).

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install modelmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add modelmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `modelmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./modelmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
