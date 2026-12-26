# vibeMOS 0.1.5

vibeMOS helps you build software with an AI assistant. It holds four skills: Core, Governed Execution, Diagnostic Probe and Visual Auditor.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install vibemos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add vibemos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `vibemos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./vibemos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
