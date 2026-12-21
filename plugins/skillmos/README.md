# skillMOS 2.0.5

Convert a skill into a plugin, build or audit SKILL.md and plugin ZIPs, preserve source files, or diagnose why a skill does not load. Includes the plugMOS module for integration contracts.

The skill instructions are written in Danish.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install skillmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add skillmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `skillmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./skillmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
