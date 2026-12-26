# poetMOS 0.1.1

poetMOS is an editor for people who have no editor: it finds what a text and its sources can carry, and what still has to be settled.

The skill instructions are written in Danish. A trial with human readers has not been run.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install poetmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add poetmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `poetmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./poetmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
