# soundMOS 0.4.7

soundMOS takes a song from idea and lyrics to composition, vocals, arrangement and a clear brief for music-AI tools, and repairs only the weakest layer.

The method is written partly in Danish. It makes no sound itself. Saving songs in Google Drive is optional and needs a Drive connection. The song handbook its page references point to is not part of this package.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install soundmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add soundmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `soundmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./soundmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
