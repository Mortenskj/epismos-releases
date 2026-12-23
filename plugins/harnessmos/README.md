# harnessMOS 0.1.4

harnessMOS checks a skill or plugin without changing it: it inspects the files, runs a bounded check where the host can run code, and says what was not covered.

The skill instructions are written in Danish. The bundled checker needs Python 3.10 or later with PyYAML and markdown-it-py. It is not a security or platform certification. It has not been tested in a hosted ChatGPT chat.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install harnessmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add harnessmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `harnessmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./harnessmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
