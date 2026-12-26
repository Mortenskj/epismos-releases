# loopMOS 0.6.8

loopMOS runs bounded loops where each round uses the feedback from the one before: an exact number of rounds, or until agreed checks pass.

The package includes hooks. They run a local Python script when you send a prompt and when a turn ends, so that a started loop is not cut short. They need Python 3.10 or later, available as `python3` (`py -3` for Codex on Windows). If that command is missing, the hook reports an error and the skills still work.

The routing test data named in the activation notes is not part of this package.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install loopmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add loopmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `loopmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./loopmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
