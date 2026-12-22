# statusMOS 0.1.5

statusMOS assesses whether a website, managed backend or AI system is ready to release: security, reliability, recovery and handover. An engineering manual in English is included.

The optional browser check needs an existing Playwright with Chromium.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install statusmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add statusmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `statusmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./statusmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
