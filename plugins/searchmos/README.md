# searchMOS 0.4.4

searchMOS writes sharper research prompts, answers questions from sources, and checks finished research reports, with counter-evidence and clear uncertainty.

It uses the web search your host already has.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install searchmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add searchmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `searchmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./searchmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
